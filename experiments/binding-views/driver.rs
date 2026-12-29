use adapton_rs::*;
use std::{cell::RefCell, io::Read, time::Instant};
thread_local! {static TAGS:RefCell<Vec<usize>>=RefCell::new(Vec::new());}
type Answer = [usize; 8];
type Env = [(usize, usize); 3];
const EMPTY: Env = [(0, 3); 3];
type Leaf = (usize, usize, Cell<usize>, Cell<Env>, Cell<Env>);
const X: usize = 0;
const Y: usize = 1;
const Z: usize = 2;
enum Expr {
    Int(i64),
    Float(f64),
    Var(usize),
    Add(Box<Expr>, Box<Expr>),
    Gt(Box<Expr>, Box<Expr>),
    If(Box<Expr>, Box<Expr>, Box<Expr>),
}
fn decode(t: usize) -> (usize, Expr) {
    use Expr::*;
    let add = |a, b| Add(Box::new(a), Box::new(b));
    let gt = |a, b| Gt(Box::new(a), Box::new(b));
    let cond = |a, b, c| If(Box::new(a), Box::new(b), Box::new(c));
    match t {
        1..=9 => (X, Int(t as i64)),
        10 => (X, Float(1.5)),
        11 => (Y, Int(1)),
        12 => (Z, add(Var(X), Var(X))),
        13 => (X, add(Var(X), Int(1))),
        14 => (Y, cond(gt(Var(X), Int(0)), add(Var(X), Int(1)), Int(0))),
        15 => (Z, cond(gt(Var(Y), Int(0)), add(Var(Y), Var(X)), Var(Y))),
        16 => (X, add(Var(Z), Int(1))),
        17 => (Y, gt(Var(X), Int(0))),
        18 => (Z, cond(Var(Y), Var(X), Int(0))),
        _ => panic!("definition"),
    }
}
thread_local! {static DEFS:Vec<(usize,Expr)>=(0..=18).map(|i|decode(i.max(1))).collect();}
fn check(env: &Env, expr: &Expr) -> (usize, usize) {
    use Expr::*;
    match expr {
        Int(n) => {
            let _ = n;
            (0, 0)
        }
        Float(n) => {
            let _ = n;
            (1, 0)
        }
        Var(v) => {
            let (id, t) = env[*v];
            (t, usize::from(id == 0))
        }
        Add(l, r) | Gt(l, r) => {
            let (a, e) = check(env, l);
            let (b, f) = check(env, r);
            (
                if matches!(expr, Gt(..)) { 2 } else { 0 },
                e + f + usize::from(matches!(a, 1 | 2)) + usize::from(matches!(b, 1 | 2)),
            )
        }
        If(c, l, r) => {
            let (t, g) = check(env, c);
            let (a, e) = check(env, l);
            let (b, f) = check(env, r);
            (
                if a == 3 { b } else { a },
                g + e + f + usize::from(t < 2) + usize::from(a != b && a != 3 && b != 3),
            )
        }
    }
}
fn scan(lo: usize, hi: usize, mut env: Env) -> (Answer, Env) {
    DEFS.with(|defs| {
        TAGS.with(|s| {
            let tags = s.borrow();
            let mut a = [0; 8];
            for i in lo..=hi {
                let tag = tags[i];
                let (name, rhs) = &defs[tag];
                let (ty, e) = check(&env, rhs);
                if i == tags[0] {
                    a = [a[0], 0, 0, tag, env[X].0, env[X].1, ty, e];
                }
                a[0] += e;
                env[*name] = (i, ty);
            }
            a[1] = env[X].0;
            a[2] = env[X].1;
            (a, env)
        })
    })
}
fn leaf((lo, hi, rev, before, after): &Leaf) -> Answer {
    get(rev);
    let (a, env) = scan(*lo, *hi, get(before));
    put(after, env);
    a
}
fn join((l, r): &(Thunk<Answer>, Thunk<Answer>)) -> Answer {
    let a = force(l);
    let mut b = force(r);
    b[0] += a[0];
    if a[3] != 0 {
        b[3..].copy_from_slice(&a[3..]);
    }
    b
}
fn name(i: usize) -> Symbol {
    Symbol::nat(i as u64)
}
fn tree(nodes: &[Thunk<Answer>], l: usize, r: usize) -> Thunk<Answer> {
    if l == r {
        return nodes[l].clone();
    }
    let m = (l + r) / 2;
    thunk(
        name(4 * m + 3),
        join,
        (tree(nodes, l, m), tree(nodes, m + 1, r)),
    )
}
fn build(levels: &[usize], k: usize) -> (Vec<Cell<usize>>, Thunk<Answer>) {
    let mut before = cell(name(0), EMPTY);
    let mut handles = Vec::new();
    let mut nodes = Vec::new();
    let mut lo = 1;
    for hi in 1..levels.len() {
        if levels[hi] < k && hi + 1 < levels.len() {
            continue;
        }
        let rev = cell(name(4 * hi), 0);
        for _ in lo..=hi {
            handles.push(rev.clone());
        }
        let after = cell(name(4 * hi + 1), EMPTY);
        nodes.push(thunk(
            name(4 * hi + 2),
            leaf,
            (lo, hi, rev, before, after.clone()),
        ));
        before = after;
        lo = hi + 1;
    }
    (handles, tree(&nodes, 0, nodes.len() - 1))
}
fn main() {
    let inc = std::env::args().nth(1).unwrap() == "inc";
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).unwrap();
    let mut nums = input
        .split_whitespace()
        .map(|x| x.parse::<usize>().unwrap());
    let mut read = || nums.next().unwrap();
    let (n, w, k, m) = (read(), read(), read(), read());
    let mut levels = vec![0];
    let mut tags = vec![w];
    for _ in 0..n {
        tags.push(read());
        levels.push(read());
    }
    TAGS.with(|s| *s.borrow_mut() = tags);
    let edits: Vec<_> = (0..m).map(|_| (read(), read())).collect();
    DEFS.with(|_| ());
    if std::env::args().nth(1).unwrap() == "history" {
        set_mode(Mode::History);
        let (handles, root, answer) = timed("initial", || {
            let (handles, root) = build(&levels, k);
            let answer = force(&root);
            (handles, root, answer)
        });
        println!("OUT {:?}", answer);
        for (j, (i, t)) in edits.into_iter().enumerate() {
            let a = timed("repair", || {
                TAGS.with(|s| s.borrow_mut()[i] = t);
                put(&handles[i - 1], j + 1);
                force(&root)
            });
            println!("OUT {:?}", a);
        }
        std::fs::write(
            std::env::args().nth(2).unwrap(),
            history::into_json(&history()),
        )
        .unwrap();
        return;
    }
    set_mode(Mode::Timing);
    let mut rows = Vec::with_capacity(m + 1);
    let mut graph = None;
    for j in 0..=m {
        let now = Instant::now();
        if j == 0 && inc {
            graph = Some(build(&levels, k));
        }
        if j > 0 {
            let (i, t) = edits[j - 1];
            TAGS.with(|s| s.borrow_mut()[i] = t);
            if let Some((handles, _)) = &graph {
                put(&handles[i - 1], j);
            }
        }
        let a = match &graph {
            Some((_, root)) => force(root),
            None => scan(1, n, EMPTY).0,
        };
        rows.push((a, now.elapsed().as_nanos()));
    }
    for (a, t) in rows {
        for x in a {
            print!("{x} ");
        }
        println!("{t}");
    }
}
