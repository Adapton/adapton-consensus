use adapton_rs::*;
use std::io::{self, BufRead};

type Inputs = (Cell<bool>, Cell<u64>, Cell<u64>);
fn pick(p: &Inputs) -> u64 { if get(&p.0) { get(&p.1) } else { get(&p.2) } }
type Arms = (Cell<bool>, Thunk<u64>, Thunk<u64>);
fn select(p: &Arms) -> u64 { force(if get(&p.0) { &p.1 } else { &p.2 }) }
fn join(p: &(Thunk<u64>, Thunk<u64>)) -> u64 { force(&p.0) + force(&p.1) }
fn left(t: &Thunk<u64>) -> u64 { force(t) + 1 }
fn right(t: &Thunk<u64>) -> u64 { force(t) * 2 }

fn trap(args: &(Cell<bool>, Symbol)) -> u64 {
    if get(&args.0) { 1 } else { force(&thunk_at(args.1.clone())) }
}

fn replay(input: impl BufRead) {
    let spans = std::env::args().any(|s| s == "--spans");
    set_mode(if std::env::args().any(|s| s == "--counts") {
        Mode::Performance
    } else { Mode::History });
    reset_stats();
    let branch = cell(Symbol::text("branch"), true);
    let x = cell(Symbol::text("left-input"), 2u64);
    let y = cell(Symbol::text("right-input"), 2u64);
    let diamond = std::env::args().any(|s| s == "--diamond");
    let p = if diamond {
        let u = thunk(Symbol::text("x-arm"), |c: &Cell<u64>| get(c) + 1, x.clone());
        let v = thunk(Symbol::text("y-arm"), |c: &Cell<u64>| get(c) * 2, y.clone());
        thunk(Symbol::text("pick-input"), select, (branch.clone(), u, v))
    } else {
        thunk(Symbol::text("pick-input"), pick, (branch.clone(), x.clone(), y.clone()))
    };
    let a = thunk(Symbol::text("left-root"), left, p.clone());
    let b = thunk(Symbol::text("right-root"), right, p.clone());
    let joined = diamond.then(|| thunk(Symbol::text("join"), join, (a.clone(), b.clone())));
    let l = thunk_at::<u64>(Symbol::text("trap-left"));
    let r = thunk_at::<u64>(Symbol::text("trap-right"));
    let root = |s: &str| match s {
        "join" => joined.as_ref().unwrap(),
        "pick-input" => &p, "left-root" => &a, "right-root" => &b, "trap-left" => &l, "trap-right" => &r, _ => panic!("unknown root")
    };
    let native = std::env::args().any(|s| s == "--native");
    let mut groups = [standing::Group::new().unwrap(), standing::Group::new().unwrap()];
    let mut handles = std::collections::HashMap::new();
    let index = |g: &str| match g { "g" => 0usize, "h" => 1, _ => panic!("unknown group") };
    let mut live: Vec<(String, String, &Thunk<u64>)> = Vec::new();
    for line in input.lines() {
        let line = line.unwrap();
        let words: Vec<_> = line.split_whitespace().collect();
        match words.as_slice() {
            ["traps"] => {
                for (n, bad) in [("trap-left","left-input"),("trap-right","right-input")] {
                    let _ = thunk(Symbol::text(n), trap, (branch.clone(), Symbol::text(bad)));
                }
            }
            ["put","branch",v] => put(&branch,v.parse().unwrap()),
            ["put","left-input",v] => put(&x,v.parse().unwrap()),
            ["put","right-input",v] => put(&y,v.parse().unwrap()),
            ["observe",group,id,r] if native => {
                let i = index(group);
                let handle = groups[i].observe(root(r)).unwrap();
                handles.insert(id.to_string(), (i, handle));
            }
            ["checkpoint",r] => checkpoint(root(r)),
            ["stabilize",group] if native => {
                if spans { time_begin(group); }
                groups[index(group)].stabilize().unwrap();
                if spans { time_end(group); }
            }
            ["release",id] if native => {
                let (i,h) = &handles[*id];
                groups[*i].release(h).unwrap();
            }
            ["value",id] if native => {
                let (i,h) = &handles[*id];
                match groups[*i].value(h) {
                    Ok(v) => print!("{v} "),
                    Err(standing::Error::Inactive) => print!("released "),
                    Err(e) => panic!("{e:?}"),
                }
            }
            ["observe",group,id,r] => {
                let t = root(r);
                force(t);
                live.push((group.to_string(), id.to_string(), t));
            }
            ["stabilize",group] => {
                for (g,_,t) in &live { if g == *group { force(t); } }
            }
            ["release",id] => live.retain(|(_,i,_)| i != *id),
            ["value",id] => match live.iter().find(|(_,i,_)| i == *id) {
                Some((_,_,t)) => print!("{} ", force(t)),
                None => print!("released "),
            },
            ["force",r] => print!("{} ", force(root(r))),
            _ => panic!("bad command")
        }
    }
    println!();
    println!("{}", count_vector_v8().map(|v| v.to_string()).join(" "));
    println!("{}", history::into_json(&history()));
}

fn main() {
    if let Some(path) = std::env::args().skip_while(|s| s != "--recover").nth(1) {
        // Catch only at the outer session boundary. replay resets the
        // engine and counters before constructing a fresh graph.
        assert!(std::panic::catch_unwind(|| replay(io::stdin().lock())).is_err());
        replay(io::BufReader::new(std::fs::File::open(path).unwrap()));
    } else {
        replay(io::stdin().lock());
    }
}
