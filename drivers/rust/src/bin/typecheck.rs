//! The type-checking experiment in adapton-rs: drivers/ocaml/typecheck.ml ported step for step (the language, the
//! checker, the programs, the edits, the order of operations and the OUT lines), so that its history agrees item for
//! item with adapton-ml's. See typecheck.ml for the language and the incremental program; in short, the context is a
//! hash trie (adapton_rs::hash_trie), the definitions the steps of a loop (adapton_rs::loops), each definition's check
//! a thunk of its own, `check-x`, whose lookups are projected gets.
//!
//!   typecheck history NAME SHAPE N K EDITS history.json
//!       N pairs of definitions [a_i = i; b_i = ...], SHAPE small or large, chunked at K; EDITS a list of i:kind (kind
//!       same, new or orig), each made then repaired. History mode. After the first run and after each repair, prints
//!       "OUT [...]": for each definition in order, its type's code times 100 plus its errors (Int 0, Float 1, Bool 2,
//!       Unknown 3), as tools/typecheck_ref.py computes it from scratch. Writes the history to the file named.
//!
//!   typecheck bench SHAPE N K [DEPTH]
//!       Performance mode, no history: one JSON line per edit, as typecheck.ml's bench prints.
use std::cell::Cell as StdCell;

use adapton_rs::hash_trie::{self as h, HashTrie};
use adapton_rs::loops::Loop;
use adapton_rs::proj::Project;
use adapton_rs::*;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Ty {
    TInt,
    TFloat,
    TBool,
    TUnknown,
}
use Ty::*;
impl Project for Ty {}

/// (a float literal, by its bits: what the checker needs of it is that it is a float, and the graph that it compares)
#[derive(Clone, Debug, PartialEq, Eq, Hash)]
enum Exp {
    Int(i64),
    Float(u64),
    Var(String),
    Bin(String, Box<Exp>, Box<Exp>),
    Gt(Box<Exp>, Box<Exp>),
    If(Box<Exp>, Box<Exp>, Box<Exp>),
}
use Exp::*;
fn float(f: f64) -> Exp {
    Float(f.to_bits())
}
fn bin(op: &str, a: Exp, b: Exp) -> Exp {
    Bin(op.into(), Box::new(a), Box::new(b))
}

fn ty_code(t: Ty) -> i64 {
    match t {
        TInt => 0,
        TFloat => 1,
        TBool => 2,
        TUnknown => 3,
    }
}

// ---- the checker: a definition's type and errors, from a lookup of its variables

fn check(look: &dyn Fn(&str) -> Option<Ty>, e: &Exp) -> (Ty, i64) {
    let arith = |t: Ty| match t {
        TFloat | TBool => 1,
        TInt | TUnknown => 0,
    };
    match e {
        Int(_) => (TInt, 0),
        Float(_) => (TFloat, 0),
        Var(x) => match look(x) {
            Some(t) => (t, 0),
            None => (TUnknown, 1),
        },
        Bin(_, a, b) => {
            let (ta, ea) = check(look, a);
            let (tb, eb) = check(look, b);
            (TInt, ea + eb + arith(ta) + arith(tb))
        }
        Gt(a, b) => {
            let (ta, ea) = check(look, a);
            let (tb, eb) = check(look, b);
            (TBool, ea + eb + arith(ta) + arith(tb))
        }
        If(c, a, b) => {
            let (tc, ec) = check(look, c);
            let (ta, ea) = check(look, a);
            let (tb, eb) = check(look, b);
            let ecnd = if matches!(tc, TInt | TFloat) { 1 } else { 0 };
            let ebr = if ta != tb && ta != TUnknown && tb != TUnknown { 1 } else { 0 };
            (if ta == TUnknown { tb } else { ta }, ec + ea + eb + ecnd + ebr)
        }
    }
}

// the variables an expression uses, once each, in the order first used
fn vars_of(e: &Exp) -> Vec<String> {
    fn go(acc: &mut Vec<String>, e: &Exp) {
        match e {
            Int(_) | Float(_) => {}
            Var(x) => {
                if !acc.contains(x) {
                    acc.push(x.clone())
                }
            }
            Bin(_, a, b) | Gt(a, b) => {
                go(acc, a);
                go(acc, b)
            }
            If(c, a, b) => {
                go(acc, c);
                go(acc, a);
                go(acc, b)
            }
        }
    }
    let mut acc = vec![];
    go(&mut acc, e);
    acc
}

// ---- the programs and the edits

// b_i's definition: small, [a_i + b_{i-1}]; large, six conditional terms over them, summed (as Hazel report 98's)
fn b_body(large: bool, i: usize) -> Exp {
    let a = Var(format!("a{}", i));
    let prev = if i == 0 { Int(0) } else { Var(format!("b{}", i - 1)) };
    if !large {
        return bin("+", a, prev);
    }
    let term = |j: i64| {
        If(
            Box::new(Gt(Box::new(a.clone()), Box::new(Int(j)))),
            Box::new(bin("-", bin("*", a.clone(), Int(j + 2)), prev.clone())),
            Box::new(bin("+", prev.clone(), Int(j))),
        )
    };
    [1, 2, 3, 4, 5].into_iter().fold(term(0), |acc, j| bin("+", acc, term(j)))
}

fn program(large: bool, n: usize) -> Vec<(String, Exp)> {
    (0..2 * n)
        .map(|j| {
            let i = j / 2;
            if j % 2 == 0 {
                (format!("a{}", i), Int(i as i64))
            } else {
                (format!("b{}", i), b_body(large, i))
            }
        })
        .collect()
}

// an edit to a_i: [same] keeps its type (i + 1000), [new] makes it a Float (1.5), [orig] puts back [i]
fn edit_exp(i: usize, kind: &str) -> Exp {
    match kind {
        "same" => bin("+", Int(i as i64), Int(1000)),
        "new" => float(1.5),
        "orig" => Int(i as i64),
        k => panic!("typecheck: no edit kind {}", k),
    }
}

// ---- the incremental program

thread_local!(static CHECKS: StdCell<u64> = const { StdCell::new(0) });

fn version_name(x: &str) -> Symbol {
    Symbol::text(&format!("ctx-{}", x))
}
fn version(depth: u32, x: &str) -> HashTrie<Ty> {
    HashTrie { name: version_name(x), depth, root: cell_at(h::node_name(&version_name(x), "/")) }
}
fn errors_cell(x: &str) -> Cell<i64> {
    cell_at(Symbol::text("errors").call(&Symbol::text(x)))
}

fn check_def(args: &(HashTrie<Ty>, Exp)) -> (Ty, i64) {
    let (trie, e) = args;
    CHECKS.with(|c| c.set(c.get() + 1));
    let found: Vec<(String, Option<Ty>)> = vars_of(e).into_iter().map(|x| {
        let t = h::find(trie, &Symbol::text(&x));
        (x, t)
    }).collect();
    check(&|x| found.iter().find(|(y, _)| y == x).and_then(|(_, t)| *t), e)
}

fn step(before: &Cell<HashTrie<Ty>>, _: &Symbol, xe: &(String, Exp)) -> HashTrie<Ty> {
    let (x, e) = xe;
    let prev = get(before);
    let (t, errs) = memo(Symbol::text(&format!("check-{}", x)), check_def, (prev.clone(), e.clone()));
    put(&errors_cell(x), errs);
    h::add(&prev, version_name(x), &Symbol::text(x), t);
    version(prev.depth, x)
}

struct Run {
    defs: Vec<(String, Exp)>,
    lp: Loop<(String, Exp), HashTrie<Ty>>,
}

fn setup(k: u64, defs: Vec<(String, Exp)>, depth: Option<u32>) -> Run {
    let depth = depth.unwrap_or_else(|| h::depth_for(None, defs.len()));
    let empty = h::empty(Symbol::text("ctx"), depth);
    let items = defs.iter().map(|(x, e)| (Symbol::text(&format!("def-{}", x)), (x.clone(), e.clone()))).collect();
    let lp = Loop::new(Symbol::text("defs"), k, items, empty, step);
    lp.run();
    Run { defs, lp }
}

fn edit(r: &mut Run, j: usize, e: Exp) {
    r.defs[j].1 = e;
    r.lp.replace(j, r.defs[j].clone());
    r.lp.run();
}

// the context after the last definition, and each definition's errors, read through the graph
fn out(r: &Run) {
    let last = get(r.lp.value_after(r.defs.len() - 1));
    let codes: Vec<String> = r
        .defs
        .iter()
        .map(|(x, _)| {
            let t = h::find(&last, &Symbol::text(x)).unwrap_or(TUnknown);
            let errs = get(&errors_cell(x));
            (100 * ty_code(t) + errs).to_string()
        })
        .collect();
    println!("OUT [{}]", codes.join(", "));
}

// ---- from scratch, without Adapton: one pass, the context an association list

fn scratch_check(defs: &[(String, Exp)]) -> i64 {
    let mut ctx: Vec<(String, Ty)> = vec![];
    let mut errs = 0;
    for (x, e) in defs {
        let (t, er) = check(&|y| ctx.iter().rev().find(|(z, _)| z == y).map(|(_, t)| *t), e);
        ctx.push((x.clone(), t));
        errs += er;
    }
    errs
}

fn parse_edits(s: &str) -> Vec<(usize, String)> {
    s.split(',')
        .filter_map(|p| {
            let v: Vec<&str> = p.split(':').collect();
            match v.as_slice() {
                [i, kind] => Some((i.parse().unwrap(), kind.to_string())),
                _ => None,
            }
        })
        .collect()
}

fn run() {
    let a: Vec<String> = std::env::args().collect();
    match a[1].as_str() {
        "history" => {
            let large = a[3] == "large";
            let (n, k): (usize, u64) = (a[4].parse().unwrap(), a[5].parse().unwrap());
            set_history_mode(true);
            let mut r = setup(k, program(large, n), None);
            out(&r);
            for (i, kind) in parse_edits(&a[6]) {
                edit(&mut r, 2 * i, edit_exp(i, &kind));
                out(&r);
            }
            std::fs::write(&a[7], history::into_json(&history())).expect("the history file");
        }
        "bench" => {
            let shape = a[2].as_str();
            let (n, k): (usize, u64) = (a[3].parse().unwrap(), a[4].parse().unwrap());
            let depth: Option<u32> = a.get(5).map(|d| d.parse().unwrap());
            set_history_mode(false);
            let defs = program(shape == "large", n);
            let t0 = std::time::Instant::now();
            let mut r = setup(k, defs, depth);
            let build = t0.elapsed().as_micros();
            for (i, kind) in [0, n / 2, n - 1].into_iter().flat_map(|i| ["same", "new", "orig"].map(|kd| (i, kd))) {
                CHECKS.with(|c| c.set(0));
                let t0 = std::time::Instant::now();
                edit(&mut r, 2 * i, edit_exp(i, kind));
                let repair = t0.elapsed().as_micros();
                let rechecked = CHECKS.with(|c| c.get());
                let t0 = std::time::Instant::now();
                std::hint::black_box(scratch_check(std::hint::black_box(&r.defs)));
                let scr = t0.elapsed().as_micros();
                println!(
                    "{{\"shape\": \"{}\", \"defs\": {}, \"k\": {}, \"depth\": {}, \"chunks\": {}, \"edit\": \"{}:{}\", \"build_us\": {}, \"rechecked\": {}, \"repair_us\": {}, \"scratch_us\": {}}}",
                    shape,
                    2 * n,
                    k,
                    depth.unwrap_or_else(|| h::depth_for(None, 2 * n)),
                    r.lp.chunk_count(),
                    i,
                    kind,
                    build,
                    rechecked,
                    repair,
                    scr
                );
            }
        }
        m => panic!("typecheck: no mode {}", m),
    }
}

fn main() {
    // (the graph's recursion runs deep: a big stack, as the merge sort's driver uses)
    std::thread::Builder::new().stack_size(1 << 30).spawn(run).unwrap().join().unwrap();
}
