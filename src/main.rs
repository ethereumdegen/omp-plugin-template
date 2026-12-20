use std::io::{self, Read, Write};

fn main() -> io::Result<()> {
    let mut text = String::new();
    io::stdin().read_to_string(&mut text)?;
    writeln!(
        io::stdout().lock(),
        "Words: {}\nLines: {}",
        text.split_whitespace().count(),
        text.lines().count(),
    )
}
