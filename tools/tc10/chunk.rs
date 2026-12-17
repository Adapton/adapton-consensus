use h::Node::{self, Branch, Leaf};
use std::cell::RefCell;
use std::collections::{BTreeSet, HashMap};
use std::time::Instant;
thread_local! {
 static READS:StdCell<usize>=const {StdCell::new(0)};
 static WRITES:StdCell<usize>=const {StdCell::new(0)};
}
struct Local {
    ptr: Cell<Node<Ty>>,
    contents: Option<View>,
    dirty: bool,
}
enum View {
    Fork(usize, Box<[Local; 2]>),
    Bucket(usize, Vec<(Symbol, Ty)>),
}
impl Local {
    fn new(ptr: Cell<Node<Ty>>) -> Self {
        Self {
            ptr,
            contents: None,
            dirty: false,
        }
    }
    fn fetch(&mut self) -> &mut View {
        self.contents.get_or_insert_with(|| {
            READS.with(|c| c.set(c.get() + 1));
            match get(&self.ptr) {
                Branch(n, l, r) => View::Fork(n, Box::new([Local::new(l), Local::new(r)])),
                Leaf(n, xs) => View::Bucket(n, xs),
            }
        })
    }
    fn access(&mut self, i: u32, key: &Symbol, value: Option<Ty>) -> Option<Ty> {
        self.dirty |= value.is_some();
        match self.fetch() {
            View::Fork(_, cs) => cs[h::bit(key, i)].access(i + 1, key, value),
            View::Bucket(_, xs) => {
                let at = xs.partition_point(|(x, _)| x < key);
                if at < xs.len() && xs[at].0 == *key {
                    let old = xs[at].1;
                    if let Some(t) = value {
                        xs[at].1 = t;
                    }
                    Some(old)
                } else {
                    if let Some(t) = value {
                        xs.insert(at, (key.clone(), t));
                    }
                    None
                }
            }
        }
    }
    fn flush(self, name: &Symbol, path: &str) -> (Cell<Node<Ty>>, usize) {
        if !self.dirty {
            return (self.ptr, 0);
        }
        let (node, delta) = match self.contents.unwrap() {
            View::Fork(n, cs) => {
                let [l, r] = *cs;
                let (a, x) = l.flush(name, &format!("{path}0"));
                let (b, y) = r.flush(name, &format!("{path}1"));
                (Branch(n + x + y, a, b), x + y)
            }
            View::Bucket(n, xs) => {
                let d = xs.len() - n;
                (Leaf(xs.len(), xs), d)
            }
        };
        WRITES.with(|c| c.set(c.get() + 1));
        (cell(h::node_name(name, path), node), delta)
    }
}
type Def = (String, Rc<Exp>);
fn output(s: &Symbol) -> Cell<Vec<i64>> {
    cell_at(Symbol::text("errors").call(s))
}
fn batch(before: &Cell<HashTrie<Ty>>, s: &Symbol, items: &Vec<Def>) -> HashTrie<Ty> {
    let prev = get(before);
    let root = RefCell::new(Local::new(prev.root));
    let mut aux = HashMap::with_capacity(items.len());
    let mut codes = Vec::with_capacity(items.len());
    for (x, e) in items {
        CHECKS.with(|c| c.set(c.get() + 1));
        let (t, err) = check(
            &|x| {
                aux.get(x)
                    .copied()
                    .or_else(|| root.borrow_mut().access(0, &Symbol::text(x), None))
            },
            e,
        );
        aux.insert(x.as_str(), t);
        codes.push(100 * ty_code(t) + err);
    }
    let mut r = root.into_inner();
    for (x, t) in aux {
        r.access(0, &Symbol::text(x), Some(t));
    }
    let name = Symbol::text("batch").call(s);
    let (ptr, _) = r.flush(&name, "/");
    put(&output(s), codes);
    HashTrie {
        name,
        depth: prev.depth,
        root: ptr,
    }
}
fn label(i: usize) -> Symbol {
    Symbol::text(&format!(
        "def-{}{}",
        if i % 2 == 0 { "a" } else { "b" },
        i / 2
    ))
}
type Row = (Rc<Exp>, Vec<(String, Option<(usize, usize)>)>);
type Plan = Vec<Vec<Row>>;
fn plan(defs: &[Def], groups: &[usize], count: usize) -> Plan {
    let mut rows = vec![vec![]; count];
    let mut env = HashMap::new();
    for (i, (x, e)) in defs.iter().enumerate() {
        let links = vars_of(e)
            .into_iter()
            .map(|v| {
                let id = env.get(&v).copied();
                (v, id)
            })
            .collect();
        rows[groups[i]].push((e.clone(), links));
        env.insert(x.clone(), (groups[i], rows[groups[i]].len() - 1));
    }
    rows
}
type SlotArgs = (usize, Vec<Row>);
fn slots(_: &Cell<()>, s: &Symbol, (a, items): &SlotArgs) {
    let mut codes = Vec::with_capacity(items.len());
    let mut types = Vec::with_capacity(items.len());
    let mut found = HashMap::new();
    for (e, links) in items {
        CHECKS.with(|c| c.set(c.get() + 1));
        let resolved: Vec<_> = links
            .iter()
            .map(|(x, id)| {
                let t = id.map(|(g, i)| {
                    if g == *a {
                        types[i]
                    } else {
                        found
                            .entry(g)
                            .or_insert_with(|| get(&cell_at::<Vec<Ty>>(label(g).tag("types"))))[i]
                    }
                });
                (x, t)
            })
            .collect();
        let (t, err) = check(
            &|x| resolved.iter().find(|(v, _)| *v == x).and_then(|(_, t)| *t),
            e,
        );
        types.push(t);
        codes.push(100 * ty_code(t) + err);
    }
    put(&cell_at(label(*a).tag("types")), types);
    put(&output(s), codes);
}
fn main() {
    let args: Vec<_> = std::env::args().collect();
    let (mode, shape) = (&*args[1], &*args[2]);
    let n: usize = args[3].parse().unwrap();
    let k: u64 = args[4].parse().unwrap();
    let adversary = matches!(shape,"fan"|"gap"|"flip");
    let scoped = adversary || shape == "scope";
    let mut defs: Vec<Def> = program(shape == "large", n / 2)
        .into_iter()
        .enumerate()
        .map(|(j, (mut x, mut e))| {
            let i = j / 2;
            if shape == "chain" && j % 2 == 1 {
                let a = Var(format!("a{i}"));
                e = if i == 0 {
                    a
                } else {
                    let prev = Var(format!("b{}", i - 1));
                    If(
                        Box::new(Gt(Box::new(a), Box::new(Int(0)))),
                        Box::new(prev.clone()),
                        Box::new(prev),
                    )
                };
            }
            if adversary {
                let (name,rhs) = match j {
                    0 => ("x", Int(0)), 1 => ("u",Int(0)),
                    2 => ("x",if shape=="flip" {Float(1.5_f64.to_bits())} else {Int(1)}),
                    _ => ("y",if shape=="gap" && j<n-1 {Int(0)} else {Var("x".into())})
                };
                return (name.into(),Rc::new(rhs))
            }
            if shape == "shadow" || scoped {
                x = format!("{}{}", if j % 2 == 0 { "a" } else { "b" }, i % 4);
                if j % 2 == 1 {
                    e = bin(
                        "+",
                        Var(format!("a{}", i % 4)),
                        if i == 0 {
                            Int(0)
                        } else {
                            Var(format!("b{}", (i - 1) % 4))
                        },
                    );
                }
            }
            (x, Rc::new(e))
        })
        .collect();
    let edits: Vec<_> = (0..30)
        .map(|j| {
            if adversary { return (2,((if j%2==0 {"u"} else {"x"}).into(),defs[2].1.clone())) }
            let i = if shape == "chain" {
                0
            } else {
                (j / 3 * 7919 + 17) % (n / 2)
            };
            let x = if scoped && j % 3 == 0 {
                "hidden".to_string()
            } else {
                defs[2 * i].0.clone()
            };
            let e = edit_exp(
                i,
                if scoped && j % 3 == 0 {
                    "orig"
                } else {
                    ["same", "new", "orig"][j % 3]
                },
            );
            (2 * i, (x, Rc::new(e)))
        })
        .collect();
    set_history_mode(false);
    let start = Instant::now();
    let cap = if mode.ends_with("16") { 16 } else { usize::MAX };
    let mut starts = vec![];
    let mut groups = vec![];
    for i in 0..n {
        if i == 0 || label(i).whole_level() >= k || i - starts[starts.len() - 1] >= cap {
            starts.push(i);
        }
        groups.push(starts.len() - 1);
    }
    let m = starts.len();
    starts.push(n);
    let mut direct = None;
    let mut trie = None;
    let mut resolved = None;
    let mut plans = vec![];
    let mut used = BTreeSet::new();
    let mut cells = vec![];
    if mode == "direct" {
        let lp = Loop::new(
            Symbol::text("defs"),
            k,
            defs.iter()
                .enumerate()
                .map(|(i, d)| (label(i), d.clone()))
                .collect(),
            TUnknown,
            shared_step,
        );
        lp.run();
        direct = Some(lp);
    } else if mode == "slots" || mode == "slots16" || matches!(mode, "local16" | "local") {
        plans = plan(&defs, &groups, m);
        if matches!(mode, "local16" | "local") {
            for (_, e) in &defs {
                used.extend(vars_of(e));
            }
        }
        let lp = Loop::new(
            Symbol::text("defs"),
            0,
            (0..m)
                .map(|g| (label(starts[g]), (g, plans[g].clone())))
                .collect(),
            (),
            slots,
        );
        lp.run();
        resolved = Some(lp);
    } else {
        let init = h::empty(Symbol::text("ctx"), std::env::var("TRIE_DEPTH").map(|d|d.parse().unwrap()).unwrap_or_else(|_|h::depth_for(None,n)));
        let lp = Loop::new(
            Symbol::text("defs"),
            0,
            (0..m)
                .map(|g| (label(starts[g]), defs[starts[g]..starts[g + 1]].to_vec()))
                .collect(),
            init,
            batch,
        );
        lp.run();
        trie = Some(lp);
    }
    let mut single = vec![];
    if direct.is_some() {
        single = defs.iter().map(|(x, _)| errors_cell(x)).collect();
    } else {
        cells.extend((0..m).map(|g| output(&label(starts[g]))));
    }
    let mut t = start;
    for turn in 0..=edits.len() {
        if turn > 0 {
            let (i, d) = &edits[turn - 1];
            let i = *i;
            let g = groups[i];
            t = Instant::now();
            let old = std::mem::replace(&mut defs[i], d.clone());
            if let Some(lp) = direct.as_mut() {
                lp.replace(i, d.clone());
                lp.run();
            }
            if let Some(lp) = trie.as_mut() {
                lp.replace(g, defs[starts[g]..starts[g + 1]].to_vec());
                lp.run();
            }
            if let Some(lp) = resolved.as_mut() {
                if scoped && matches!(mode, "local16" | "local") {
                    let mut dirty = BTreeSet::from([g]);
                    plans[g][i - starts[g]].0 = d.1.clone();
                    if old.0 != d.0 {
                        for x in [&old.0, &d.0] {
                            if !used.contains(x) {
                                continue;
                            }
                            for j in i + 1..n {
                                if vars_of(&defs[j].1).contains(x) {
                                    let q = groups[j];
                                    let links = &mut plans[q][j - starts[q]].1;
                                    for (v, id) in links.iter_mut() {
                                        if v == x {
                                            let prev = (0..j)
                                                .rev()
                                                .find(|&h| defs[h].0 == *v)
                                                .map(|h| (groups[h], h - starts[groups[h]]));
                                            if *id != prev {
                                                *id = prev;
                                                dirty.insert(q);
                                            }
                                        }
                                    }
                                }
                                if defs[j].0 == *x {
                                    break;
                                }
                            }
                        }
                    }
                    for q in dirty {
                        lp.replace(q, (q, plans[q].clone()));
                    }
                } else if scoped {
                    let next = plan(&defs, &groups, m);
                    for q in 0..m {
                        if plans[q] != next[q] {
                            lp.replace(q, (q, next[q].clone()));
                        }
                    }
                    plans = next;
                } else {
                    plans[g][i - starts[g]].0 = d.1.clone();
                    lp.replace(g, (g, plans[g].clone()));
                }
                lp.run();
            }
        }
        let graph = t.elapsed();
        let t1 = Instant::now();
        let mut codes = Vec::with_capacity(n);
        if direct.is_some() {
            codes.extend(single.iter().map(get));
        } else {
            for c in &cells {
                codes.extend(get(c));
            }
        }
        let output_time = t1.elapsed();
        let t2 = Instant::now();
        let truth = fresh(&defs);
        let plain = t2.elapsed();
        assert_eq!(codes, truth);
        let us = |v: std::time::Duration| v.as_secs_f64() * 1e6;
        println!(
            "{mode},{shape},{n},{k},{m},{},{:.3},{:.3},{:.3},{},{},{}",
            turn as i32 - 1,
            us(graph),
            us(output_time),
            us(plain),
            CHECKS.with(|c| c.replace(0)),
            READS.with(|c| c.replace(0)),
            WRITES.with(|c| c.replace(0))
        );
    }
}
