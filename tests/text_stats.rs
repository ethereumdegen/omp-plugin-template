use std::io::Write;
use std::process::{Command, Stdio};

fn count(input: &str) -> String {
    let mut child = Command::new(env!("CARGO_BIN_EXE_omp-template-text-stats"))
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    child
        .stdin
        .take()
        .unwrap()
        .write_all(input.as_bytes())
        .unwrap();
    let output = child.wait_with_output().unwrap();
    assert!(output.status.success());
    String::from_utf8(output.stdout).unwrap()
}

#[test]
fn counts_unicode_words_and_crlf_lines_without_a_phantom_final_line() {
    assert_eq!(count("café\u{2003}茶\r\n🤖\r\n"), "Words: 3\nLines: 2\n");
}

#[test]
fn empty_input_has_no_lines_or_words() {
    assert_eq!(count(""), "Words: 0\nLines: 0\n");
}
