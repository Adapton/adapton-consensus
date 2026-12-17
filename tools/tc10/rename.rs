fn main() {
    let args: Vec<_> = std::env::args().collect();
    let k: u64 = args[2].parse().unwrap();
    let rows: Vec<_> = args[3].split(',').collect();
    let n = rows.len();
    let slot = |i: usize| Symbol::text(&format!("slot{i}"));
    let mut names: Vec<_> = (1..=n).collect();
    let source = |names: &[usize]| -> Vec<Def> {
        rows.iter()
            .enumerate()
            .map(|(j, &r)| {
                let var = |s: &str| Var(format!("x{}", names[s.parse::<usize>().unwrap()]));
                let e = match r {
                    "I" => Int(0),
                    "F" => float(1.5),
                    s => {
                        let (a, b) = s.split_once('.').unwrap();
                        bin("+", var(a), var(b))
                    }
                };
                (format!("x{}", names[j]), Rc::new(e))
            })
            .collect()
    };
    let mut defs = source(&names);
    set_history_mode(false);
    let mut t = Instant::now();
    let mut starts: Vec<_> = (0..n)
        .filter(|&i| i == 0 || slot(i).whole_level() >= k)
        .collect();
    let m = starts.len();
    starts.push(n);
    let items = (0..m)
        .map(|i| (slot(starts[i]), defs[starts[i]..starts[i + 1]].to_vec()))
        .collect();
    let mut lp = Loop::new(
        Symbol::text("rename"),
        0,
        items,
        h::empty(Symbol::text("ctx"), h::depth_for(None, n)),
        batch,
    );
    let edits: Vec<usize> = args[4].split(',').map(|s| s.parse().unwrap()).collect();
    for j in 0..=edits.len() {
        if j > 0 {
            names[edits[j - 1]] = n + j;
            let next = source(&names);
            let changed: Vec<_> = (0..m)
                .filter(|&g| defs[starts[g]..starts[g + 1]] != next[starts[g]..starts[g + 1]])
                .collect();
            defs = next;
            t = Instant::now();
            for g in changed {
                lp.replace(g, defs[starts[g]..starts[g + 1]].to_vec());
            }
        }
        lp.run();
        let elapsed = t.elapsed();
        let codes: Vec<_> = (0..m)
            .flat_map(|g| get(&output(&slot(starts[g]))))
            .collect();
        assert_eq!(codes, fresh(&defs));
        println!(
            "TIME 0 {} 0 {}",
            elapsed.as_nanos(),
            CHECKS.with(|x| x.replace(0))
        );
        println!("OUT {codes:?}");
    }
}
