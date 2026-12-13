//! The experiment in adapton-rs (history mode): the same steps the Fumola and OCaml drivers take, in the same order.
//! Prints one line per force of the output ("OUT [..]", the sorted output's values) and writes the history, in
//! Fumola's IntoJSON shape, to the file named.
//!
//!   consensus experiments.json NAME history.json
use adapton_rs::level_tree::{self as lt, ChunkList, OutChunk, Tree};
use adapton_rs::*;

fn nat_le(a: &u64, b: &u64) -> bool {
    a <= b
}
fn out_body(sorted: &Thunk<ChunkList<u64>>) -> Option<Tree<OutChunk<u64>>> {
    within_space(&sym!(outputTree), || lt::chunk_stream_tree(&force(sorted)))
}

fn run() {
    let a: Vec<String> = std::env::args().collect();
    let all: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(&a[1]).expect("experiments.json")).expect("JSON");
    let ex = all.as_array().unwrap().iter().find(|e| e["name"] == a[2].as_str()).expect("an experiment by that name");
    let num = |k: &str| ex[k].as_u64().unwrap();
    let (n, k, s, seed) = (num("n"), num("k"), num("sticky_above"), num("seed"));
    let removals: Vec<usize> = ex["removals"].as_array().unwrap().iter().map(|p| p.as_u64().unwrap() as usize).collect();

    set_history_mode(true);
    lt::set_sticky_level(k + s);
    let raw: Vec<(Symbol, u64)> = random::generate_random_input(seed as u32, n as u32).into_iter().map(|(i, x)| (Symbol::nat(i), x)).collect();
    let chunks = lt::chunk_input(&lt::sticky_input(&raw), k);
    let head = within_space(&sym!(inputList), || cell(sym!(inputHead), list::from_iter(chunks)));
    let sorted = within_space(&sym!(mergeSort), || lt::balanced_chunk_sort_by(&head, k, nat_le));
    let out_tree = thunk(sym!(OutTree), out_body, sorted);
    println!("OUT {:?}", lt::chunk_tree_vals(&force(&out_tree)));
    for p in removals {
        lt::chunk_remove(&head, &lt::sticky_symbol(&raw[p].0));
        println!("OUT {:?}", lt::chunk_tree_vals(&force(&out_tree)));
    }
    std::fs::write(&a[3], history::into_json(&history())).expect("the history file");
}

fn main() {
    // (the graph's recursion runs deep: a big stack, as adapton-rs's benches use)
    std::thread::Builder::new().stack_size(1 << 30).spawn(run).unwrap().join().unwrap();
}
