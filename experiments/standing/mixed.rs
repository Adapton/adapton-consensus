// Appended to the standard typecheck driver after step.
use std::io::{self, BufRead};

type Inputs = (Cell<HashTrie<Ty>>, Vec<String>);
fn diagnostics((last, keys): &Inputs) -> Vec<i64> {
    let trie = get(last);
    keys.iter().map(|x| {
        let t = h::find(&trie, &Symbol::text(x)).unwrap_or(TUnknown);
        100 * ty_code(t) + get(&errors_cell(x))
    }).collect()
}

fn view((root, args): &(Thunk<()>, Inputs)) -> Vec<i64> {
    force(root);
    diagnostics(args)
}

fn emit(codes: &[i64]) {
    println!("{}|{}", count_vector_v8().map(|x|x.to_string()).join(","),
             codes.iter().map(i64::to_string).collect::<Vec<_>>().join(","));
}

fn main() {
    let mut lines = io::stdin().lock().lines().map(Result::unwrap);
    let header = lines.next().unwrap();
    let args: Vec<_> = header.split_whitespace().collect();
    let n = args[1].parse::<usize>().unwrap();
    let manual = args[3] == "manual";
    set_mode(Mode::History);
    reset_stats();
    let defs = program(args[0]=="large",n);
    let empty = h::empty(Symbol::text("ctx"), h::depth_for(None, defs.len()));
    let items = defs.iter().map(|(x,e)| (Symbol::text(&format!("def-{}",x)),(x.clone(),e.clone()))).collect();
    let mut lp = Loop::new(Symbol::text("defs"),args[2].parse().unwrap(),items,empty,step);
    let root = lp.root().unwrap().clone();
    let inputs: Inputs = (lp.value_after(2*n-1).clone(),defs.iter().map(|(x,_)| x.clone()).collect());
    let panel = thunk(Symbol::text("problems"),view,(root.clone(),inputs.clone()));
    let mut group = standing::Group::new().unwrap();
    let mut handle = None;
    let mut active = false;
    emit(&[]);
    for line in lines {
        let mut codes = vec![];
        match line.split_whitespace().collect::<Vec<_>>().as_slice() {
            ["observe"] => {
                assert!(!active);
                if manual { force(&root); } else { handle = Some(group.observe(&root).unwrap()); }
                active=true;
                checkpoint(&root);
            }
            ["release"] => {
                if !manual { group.release(handle.as_ref().unwrap()).unwrap(); }
                active=false;
            }
            ["edit",i,kind] => {
                let j=i.parse::<usize>().unwrap();
                lp.replace(2*j,(defs[2*j].0.clone(),edit_exp(j,kind)));
            }
            ["batch"] => {
                if manual { if active { force(&root); } } else { group.stabilize().unwrap(); }
                if active { checkpoint(&root); }
            }
            ["panel"] => { codes=force(&panel); checkpoint(&panel); }
            ["inspect"] => codes=diagnostics(&inputs),
            _ => panic!("bad command"),
        }
        emit(&codes);
    }
    println!("{}",history::into_json(&history()));
}