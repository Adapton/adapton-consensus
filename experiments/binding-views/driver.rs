use adapton_rs::*;
use std::{cell::RefCell, io::Read, time::Instant};
thread_local! {static TAGS:RefCell<Vec<usize>>=RefCell::new(Vec::new());}
type Answer = [usize; 8];
type Binding = (usize, usize);
type Leaf = (usize, usize, Cell<usize>, Cell<Binding>, Cell<Binding>);
fn scan(lo: usize, hi: usize, (id, ty): Binding) -> Answer {
    TAGS.with(|s| {
        let tags = s.borrow();
        let mut a = [0, id, ty, 0, 0, 0, 0, 0];
        for i in lo..=hi {
            let t = tags[i];
            let e = if a[2] == 0 {
                0
            } else {
                match t {
                    12 => 2,
                    13 => 1,
                    _ => 0,
                }
            };
            let rhs = usize::from(t == 10);
            if i == tags[0] {
                a = [a[0], a[1], a[2], t, a[1], a[2], rhs, e];
            }
            a[0] += e;
            if t != 11 && t != 12 {
                a[1] = i;
                a[2] = rhs;
            }
        }
        a
    })
}
fn leaf((lo, hi, rev, before, after): &Leaf) -> Answer {
    get(rev);
    let a = scan(*lo, *hi, get(before));
    put(after, (a[1], a[2]));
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
    let mut before = cell(name(0), (0, 3));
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
        let after = cell(name(4 * hi + 1), (0, 3));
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
            None => scan(1, n, (0, 3)),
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
