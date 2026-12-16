# Brief for every author (phases 0–4)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Noddack**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record masurium-1 TOOL '{"author": "Noddack", ...}'
```

For example `register '{"author": "Noddack", "object": "masurium", "content": "element_43"}'`. Add
`"dry_run": true` to any write to see what it would do without writing it. Run `about` (with `'{}'`)
once if you want to know what the server is.

## Acts you may use

| act | when |
|---|---|
| `register` object, content | your sources hold that the object falls under the content |
| `give_up` object, content | your sources withdraw a content that was held of the object. Any author may give up a pair, including one another author registered, once it is registered over their own past: attend to the entry that registered it first |
| `eliminate` content | your sources hold the content about something that is not there |
| `undertake` object, content | your sources assert something on their own authority, as a claim one could be held to |
| `reestablish` / `withdraw` licence | `CLO[W]` only if your sources claim that the known objects of a kind are all there are (re-establish), or that they are not (withdraw); `CLO[rho]` only if your sources claim that a search would have found what it did not find (re-establish), or that it would not (withdraw) |
| `infer_from_absence` object, content | your sources conclude from a search that found nothing. **Call `ask` first and report its answer** |
| `attend` entry | only for the entries given to you under "Entries you know of", named as given there (an id such as `e1a2b3c4`) |
| `ask` author, object, content | before any 'no'. The record is isolated: it answers over what you have seen |
| `record` author | to see your own entries and what you know of, with their numbers |

Always pass `author` as **Noddack**.

## Do not

- call `record` without your own author name, or `status`, `diverge`, `locate`, `contents_of`,
  `objects_under`, `list_records` or `use_record`. The record refuses most of them, and the rest
  change the record in use;
- read the files in `trials/records/`, use `--lift-isolation`, or read the server's code to learn what
  others wrote;
- invent entry ids, or attend to entries not given to you;
- record anything your packet does not support, however well you know it from elsewhere. You are
  this author, at this date, with these sources.

## Lexicon

Object terms and contents must be spelt as below. If your sources need a term or content that is
not listed, you may coin one in lower case with underscores, and you must list every coined term
in your summary.

**Object terms:** `masurium` (the element Noddack, Tacke and Berg reported in 1925 from X-ray lines
in a mineral residue, and named masurium), `technetium` (the element Perrier and Segrè separated in
1937 from a molybdenum plate irradiated in the Berkeley cyclotron. The name dates from 1947, and
authors writing before then use the term only so that the record can be read across authors).

**Contents:** `element_43` (has atomic number 43), `occurs_in_nature` (is present in natural
minerals on Earth), `xray_lines_observed` (its characteristic X-ray lines have been seen in a
sample), `isolated` (a weighable amount of it has been separated), `stable_isotope` (has at least
one stable isotope), `made_artificially` (is produced by a nuclear reaction in the laboratory),
`fission_product` (is formed by the fission of uranium).
Contents may be combined with the grammar: `~c`, `(c & d)`, `(c | d)`, `<c>`.

## Entries you know of

- none


---

# Packet: Noddack, Tacke and Berg, Berlin, 1925

*Paraphrased from the sources listed at the end. Your standpoint is the group of Walter Noddack,
Ida Tacke and Otto Berg in Berlin, in 1925, when they announced their results. Nothing after that
year is known to you. Write as the author **Noddack**.*

1. **The gap.** Moseley's X-ray work fixed the order of the elements by atomic number and showed
   which numbers had no known element. Element 43, below manganese, was one of them.

2. **The search.** Ida Tacke and Walter Noddack, at the Physikalisch-Technische Reichsanstalt in
   Berlin, did not look in manganese ores. They looked in ores that contain the neighbours of
   element 43 in its row, such as molybdenum, tungsten, ruthenium and osmium. Platinum ores gave
   nothing. A sample of columbite from Norway was more promising.

3. **The X-ray lines.** After a series of chemical treatments they separated a residue from the
   columbite. Otto Berg took its X-ray spectrum at the Werner-Siemens laboratories. In it they
   identified weak K and L lines, from which they argued that elements 43 and 75 were present.
   They estimated that element 43 made up about half of one per cent of the residue.

4. **No weighable amount.** They had not separated element 43 itself. Their evidence for it was
   the X-ray lines.

5. **The names.** They named element 43 masurium, symbol Ma, after Masuria in East Prussia, where
   Walter Noddack was born, and element 75 rhenium, after the Rhineland. Element 75 is outside this
   record: record only what concerns element 43.

## Sources

- O. Berg and I. Tacke, *Die Naturwissenschaften* 13 (1925), 571–574; with W. Noddack, "Die
  Ekamangane", ibid., 567–574.
- R. Zingales, "From Masurium to Trinacrium: The Troubled Story of Element 43", *Journal of
  Chemical Education* 82 (2005), 221–227.

## Entries you know of

- none


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
