//! The list-tree experiments in adapton-rs: drivers/ocaml/listtree.ml ported step for step (the program, the edits,
//! the order of operations and the OUT lines), so that its history agrees item for item with adapton-ml's. A list of
//! named cells becomes a chunked level tree, and the tree a list again, each by a DCG (adapton_rs::list_tree), across
//! edits to one element at a time. See listtree.ml for the program; in short:
//!
//!   inputHead := the list (space inputList, the cell after each element named by its symbol)
//!   InTree := thunk { within space inputTree { list_tree::from_list K (inputHead) } }
//!   (tree only) treeRoot := force InTree
//!   OutList := thunk { within space outputList { list_tree::to_list (force InTree, or get treeRoot) } }
//!
//! In MODE list the edits go to the input list (the cell before the element put, found by the driver's own record of
//! the list's order, no walk); in MODE tree they go to the tree (list_tree::remove and list_tree::replace). The demand
//! is OutList forced, nothing more; its values are read back with peek (outside the semantics: no edge, no demand).
//!
//!   listtree history NAME MODE N K SEED EDITS history.json      (EDITS p:remove or p:VALUE, ...)
//!   listtree bench MODE N K SEED EDITS
//!       Performance mode, no history: one JSON line for the first run and one per edit, as listtree.ml's bench
//!       prints. An edit's time is the edit and the output forced again; reading the output back is not timed.
use std::collections::HashMap;
use std::time::Instant;

use adapton_rs::list::{self, List, ListCell};
use adapton_rs::list_tree::{self as lt, Tree};
use adapton_rs::*;

fn in_tree(args: &(u64, Cell<List<u64>>)) -> Option<Tree<u64>> {
    within_space(&sym!(inputTree), || lt::from_list(args.0, &args.1))
}
fn out_list(t: &Thunk<Option<Tree<u64>>>) -> List<u64> {
    within_space(&sym!(outputList), || lt::to_list(&force(t)))
}
fn out_list_root(root: &Cell<Option<Tree<u64>>>) -> List<u64> {
    within_space(&sym!(outputList), || lt::to_list(&get(root)))
}

fn parse_edits(s: &str) -> Vec<(usize, Option<u64>)> {
    s.split(',')
        .filter_map(|e| {
            let v: Vec<&str> = e.split(':').collect();
            match v.as_slice() {
                [p, "remove"] => Some((p.parse().unwrap(), None)),
                [p, x] => Some((p.parse().unwrap(), Some(x.parse().unwrap()))),
                _ => None,
            }
        })
        .collect()
}

/// the experiment's program; `first` is called after the first run, `after` after each edit (with the edit's index,
/// its position and its own time in microseconds), each given the output's force and its values' read-back
fn program(
    tree_mode: bool,
    n: usize,
    k: u64,
    seed: u32,
    edits: &[(usize, Option<u64>)],
    first: &mut dyn FnMut(&dyn Fn(), &dyn Fn() -> Vec<u64>),
    after: &mut dyn FnMut(usize, usize, u128, &dyn Fn(), &dyn Fn() -> Vec<u64>),
) {
    let raw: Vec<(Symbol, u64)> = random::generate_random_input(seed, n as u32).into_iter().map(|(i, x)| (Symbol::nat(i), x)).collect();
    let head = within_space(&sym!(inputList), || cell(sym!(inputHead), list::from_iter(raw.clone())));
    let tree = thunk(sym!(InTree), in_tree, (k, head.clone()));
    let root = if tree_mode { Some(cell(sym!(treeRoot), force(&tree))) } else { None };
    let out = match &root {
        Some(r) => thunk(sym!(OutList), out_list_root, r.clone()),
        None => thunk(sym!(OutList), out_list, tree.clone()),
    };
    // (forcing OutList makes or repairs the output, which is all the experiment demands; its values are read back
    // with peek, outside the semantics, recording no edge)
    let vals = || lt::peek_vals(&force(&out));
    let force_out = || {
        force(&out);
    };
    first(&force_out, &vals);
    // the driver's record of the list: each position's neighbour before it, and its position, by symbol
    let pos_tbl: HashMap<Symbol, usize> = raw.iter().enumerate().map(|(i, (s, _))| (s.clone(), i)).collect();
    let pos = |s: &Symbol| pos_tbl[s];
    let mut prev: Vec<isize> = (0..n as isize).map(|i| i - 1).collect();
    let mut next: Vec<isize> = (0..n as isize).map(|i| if i + 1 < n as isize { i + 1 } else { -1 }).collect();
    let list_cell = |i: isize| if i < 0 { head.clone() } else { cell_at(sym!(inputList).call(&raw[i as usize].0)) };
    for (j, &(p, edit)) in edits.iter().enumerate() {
        let s = &raw[p].0;
        let te = Instant::now();
        match (edit, &root) {
            (None, Some(r)) => lt::remove(&pos, &sym!(inputTree), r, s),
            (Some(x), Some(r)) => lt::replace(&pos, r, s, x),
            (None, None) => put(&list_cell(prev[p]), get(&list_cell(p as isize))),
            (Some(x), None) => put(&list_cell(prev[p]), Some(ListCell { element: x, symbol: s.clone(), next: list_cell(p as isize) })),
        }
        if edit.is_none() {
            if prev[p] >= 0 {
                next[prev[p] as usize] = next[p];
            }
            if next[p] >= 0 {
                prev[next[p] as usize] = prev[p];
            }
        }
        let edit_us = te.elapsed().as_micros();
        after(j, p, edit_us, &force_out, &vals);
    }
}

fn print_out(a: &[u64]) {
    println!("OUT [{}]", a.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(", "));
}

fn run() {
    let a: Vec<String> = std::env::args().collect();
    let num = |j: usize| a[j].parse::<usize>().unwrap();
    match a[1].as_str() {
        "history" => {
            let tree_mode = a[3] == "tree";
            let (n, k, seed) = (num(4), num(5) as u64, num(6) as u32);
            set_history_mode(true);
            program(tree_mode, n, k, seed, &parse_edits(&a[7]), &mut |_, v| print_out(&v()), &mut |_, _, _, _, v| print_out(&v()));
            std::fs::write(&a[8], history::into_json(&history())).expect("the history file");
        }
        "bench" => {
            let mode = a[2].clone();
            let (n, k, seed) = (num(3), num(4) as u64, num(5) as u32);
            set_history_mode(false);
            reset_stats();
            let t0 = std::cell::Cell::new(Instant::now());
            program(
                mode == "tree",
                n,
                k,
                seed,
                &parse_edits(&a[6]),
                &mut |f, v| {
                    f();
                    let t = t0.get().elapsed().as_micros();
                    let st = stats();
                    let len = v().len();
                    println!(
                        "{{\"exp\": \"listtree\", \"mode\": \"{}\", \"n\": {}, \"k\": {}, \"step\": \"first\", \"us\": {}, \"len\": {}, \"gets\": {}, \"reevals\": {}}}",
                        mode, n, k, t, len, st.gets, st.reevaluations
                    );
                    reset_stats();
                    t0.set(Instant::now());
                },
                &mut |j, p, edit_us, f, v| {
                    // (the edit and the repair alone: the driver's own bookkeeping between edits is not timed)
                    let tf = Instant::now();
                    f();
                    let t = edit_us + tf.elapsed().as_micros();
                    let st = stats();
                    let len = v().len();
                    println!(
                        "{{\"exp\": \"listtree\", \"mode\": \"{}\", \"n\": {}, \"k\": {}, \"step\": \"edit {}\", \"pos\": {}, \"us\": {}, \"edit_us\": {}, \"len\": {}, \"gets\": {}, \"reevals\": {}}}",
                        mode, n, k, j, p, t, edit_us, len, st.gets, st.reevaluations
                    );
                    reset_stats();
                },
            );
        }
        _ => {
            eprintln!("listtree history NAME MODE N K SEED EDITS out.json | bench MODE N K SEED EDITS");
            std::process::exit(2);
        }
    }
}

fn main() {
    // (the graph's recursion runs deep: a big stack, as the merge sort's driver uses)
    std::thread::Builder::new().stack_size(1 << 30).spawn(run).unwrap().join().unwrap();
}
