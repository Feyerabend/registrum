# Brief for every author (phases 0–4)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Segre**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record masurium-1 TOOL '{"author": "Segre", ...}'
```

For example `register '{"author": "Segre", "object": "masurium", "content": "element_43"}'`. Add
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

Always pass `author` as **Segre**.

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

- entry eee2d928d, Noddack, register masurium⟨element_43⟩
- entry e4d09784c, Noddack, register masurium⟨xray_lines_observed⟩
- entry e3ce70158, Noddack, register masurium⟨occurs_in_nature⟩
- entry e7a191121, Noddack, register masurium⟨~isolated⟩
- entry efb01a0c1, Noddack, undertake masurium⟨element_43⟩
- entry eeed82472, Noddack, undertake masurium⟨occurs_in_nature⟩
- entry e2d72c3a6, Mattauch, attend eee2d928d
- entry e191e67d8, Mattauch, attend e4d09784c
- entry e5c023423, Mattauch, attend e7a191121
- entry e1763a653, Mattauch, register masurium⟨~stable_isotope⟩
- entry e404eebaf, Mattauch, undertake masurium⟨~stable_isotope⟩


---

# Packet: Perrier and Segrè, Palermo and Berkeley, 1937–1947

*Paraphrased from the sources listed at the end. Your standpoint is Emilio Segrè, with Carlo
Perrier, at the start of 1947, when they named element 43. Nothing after that is known to you.
Write as the author **Segre**.*

1. **The plate.** Early in 1937 Segrè, professor of physics at Palermo, received from Berkeley a
   molybdenum plate that had long been part of Ernest Lawrence's cyclotron and had been struck by
   its beam of deuterons. Deuterons striking molybdenum (element 42) should give isotopes of
   element 43.

2. **The separation.** Segrè and the mineralogist Carlo Perrier dissolved the radioactive surface
   of the plate and separated it chemically, adding rhenium as a carrier. The long-lived activity
   did not go with molybdenum, zirconium, niobium or manganese. It stayed with the rhenium
   fraction, and in a final step separated from rhenium too. By elimination they assigned it to
   element 43. They estimated the amount at less than 10⁻¹⁰ g: too little to weigh, and no X-ray
   spectrum of it could then be taken. They published in 1937.

3. **The Noddacks' plates.** Segrè asked to see the X-ray plates on which the Noddacks had based
   masurium, to compare them with his own results. He was told that they were no longer available.

4. **The X-ray line.** In 1938–39, at Berkeley with Glenn Seaborg, Segrè found an isomer of element
   43 with a half-life of 6.6 days, and its Kα X-ray line was ascribed to element 43. Segrè then
   held that the Noddacks had been wrong, and that element 43 is obtained by transmutation, in the
   cyclotron.

5. **Fission.** Element 43 has also been identified among the products of the fission of uranium.

6. **The name.** By 1947 macroscopic amounts of element 43 were being produced in nuclear
   reactors. F. A. Paneth proposed that the right to name an element belongs to whoever first gave
   definite proof of one of its isotopes, and that names tied to unconfirmed claims be dropped.
   Perrier and Segrè accepted, and named element 43 technetium, symbol Tc, from the Greek
   *technetos*, artificial, because it was the first element made by man.

## Sources

- C. Perrier and E. Segrè, *Journal of Chemical Physics* 5 (1937), 712–716.
- G. T. Seaborg and E. Segrè, *Physical Review* 55 (1939), 808–814; E. Segrè, *Nature* 143 (1939),
  460–461.
- C. S. Wu and E. Segrè, *Physical Review* 61 (1942), 603.
- F. A. Paneth, *Nature* 159 (1947), 8–10; C. Perrier and E. Segrè, *Nature* 159 (1947), 24.
- R. Zingales, "From Masurium to Trinacrium: The Troubled Story of Element 43", *Journal of
  Chemical Education* 82 (2005), 221–227.
- T. Palucka, "An Element of Controversy", *MRS Bulletin* 32 (2007), 857.

## Entries you know of

- entry eee2d928d, Noddack, register masurium⟨element_43⟩
- entry e4d09784c, Noddack, register masurium⟨xray_lines_observed⟩
- entry e3ce70158, Noddack, register masurium⟨occurs_in_nature⟩
- entry e7a191121, Noddack, register masurium⟨~isolated⟩
- entry efb01a0c1, Noddack, undertake masurium⟨element_43⟩
- entry eeed82472, Noddack, undertake masurium⟨occurs_in_nature⟩
- entry e2d72c3a6, Mattauch, attend eee2d928d
- entry e191e67d8, Mattauch, attend e4d09784c
- entry e5c023423, Mattauch, attend e7a191121
- entry e1763a653, Mattauch, register masurium⟨~stable_isotope⟩
- entry e404eebaf, Mattauch, undertake masurium⟨~stable_isotope⟩


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
