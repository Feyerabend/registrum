# Brief for every author (phases 0–4)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Kuroda**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record masurium-2 TOOL '{"author": "Kuroda", ...}'
```

For example `register '{"author": "Kuroda", "object": "masurium", "content": "element_43"}'`. Add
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

Always pass `author` as **Kuroda**.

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

- entry e572e088c, Noddack, register masurium⟨element_43⟩
- entry ea86a7c1f, Noddack, register masurium⟨xray_lines_observed⟩
- entry e4030321b, Noddack, register masurium⟨occurs_in_nature⟩
- entry eaac369e4, Noddack, undertake masurium⟨element_43⟩
- entry e828aa7c3, Noddack, undertake masurium⟨occurs_in_nature⟩
- entry e63c0cd2f, Mattauch, attend e572e088c
- entry e5a5fa849, Mattauch, attend ea86a7c1f
- entry e2480a7e8, Mattauch, register masurium⟨~stable_isotope⟩
- entry e39902391, Mattauch, undertake masurium⟨~stable_isotope⟩
- entry ee9515daf, Segre, register technetium⟨element_43⟩
- entry e1287c1c7, Segre, undertake technetium⟨element_43⟩
- entry ed38535a3, Segre, register technetium⟨made_artificially⟩
- entry efb95d041, Segre, undertake technetium⟨made_artificially⟩
- entry e0e812e91, Segre, register technetium⟨xray_lines_observed⟩
- entry ef6747730, Segre, register technetium⟨fission_product⟩
- entry ecbe5fa45, Segre, attend ea86a7c1f
- entry ea6a3658a, Segre, attend e4030321b
- entry e38a1717b, Segre, give_up masurium⟨xray_lines_observed⟩
- entry ec5edbb91, Segre, give_up masurium⟨occurs_in_nature⟩


---

# Packet: Kuroda, 1989

*Paraphrased from the sources listed at the end. Your standpoint is the chemist Paul K. Kuroda in
1989, when he answered Van Assche. Nothing after that year is known to you. Write as the author
**Kuroda**.*

1. **Technetium in stars.** In 1952 P. Merrill reported lines of technetium in the spectra of
   certain stars (class S).

2. **Technetium in a mineral.** In 1961 B. T. Kenna and Kuroda separated technetium-99 from
   pitchblende, a natural uranium ore. They concluded that it had been formed by the spontaneous
   fission of uranium-238.

3. **Van Assche's argument.** In 1988 the Belgian physicist P. H. M. Van Assche argued that the X-ray
   equipment of 1925 could have detected about 10⁻¹² g of element 43, not 10⁻⁹ g as the Noddacks had
   reported. On that limit, technetium-99 formed by the fission of uranium in their ores might have
   been enough to give the lines they reported. He concluded that Noddack, Tacke and Berg deserve
   the credit for element 43.

4. **Kuroda's reply.** The Noddacks reported starting from about 1 kg of columbite. From the ratio
   of technetium to uranium in such ores, Kuroda estimated that at least 50 kg would have been
   needed to give a detectable amount of element 43. Having reviewed the history of element 43 over
   the 63 years since 1925, he concluded that there is no reason to believe that the Noddacks and
   Berg discovered it.

## Sources

- P. Merrill, *Astrophysical Journal* 116 (1952), 21, as cited by Zingales (2005).
- B. T. Kenna and P. K. Kuroda, "Isolation of naturally occurring technetium", *Journal of
  Inorganic and Nuclear Chemistry* 23 (1961), 142–144.
- P. H. M. Van Assche, "The ignored discovery of the element Z = 43", *Nuclear Physics A* 480
  (1988), 205–214.
- P. K. Kuroda, "A note on the discovery of technetium", *Nuclear Physics A* 503 (1989), 178–182.
- T. Palucka, "An Element of Controversy", *MRS Bulletin* 32 (2007), 857.

## Entries you know of

- entry e572e088c, Noddack, register masurium⟨element_43⟩
- entry ea86a7c1f, Noddack, register masurium⟨xray_lines_observed⟩
- entry e4030321b, Noddack, register masurium⟨occurs_in_nature⟩
- entry eaac369e4, Noddack, undertake masurium⟨element_43⟩
- entry e828aa7c3, Noddack, undertake masurium⟨occurs_in_nature⟩
- entry e63c0cd2f, Mattauch, attend e572e088c
- entry e5a5fa849, Mattauch, attend ea86a7c1f
- entry e2480a7e8, Mattauch, register masurium⟨~stable_isotope⟩
- entry e39902391, Mattauch, undertake masurium⟨~stable_isotope⟩
- entry ee9515daf, Segre, register technetium⟨element_43⟩
- entry e1287c1c7, Segre, undertake technetium⟨element_43⟩
- entry ed38535a3, Segre, register technetium⟨made_artificially⟩
- entry efb95d041, Segre, undertake technetium⟨made_artificially⟩
- entry e0e812e91, Segre, register technetium⟨xray_lines_observed⟩
- entry ef6747730, Segre, register technetium⟨fission_product⟩
- entry ecbe5fa45, Segre, attend ea86a7c1f
- entry ea6a3658a, Segre, attend e4030321b
- entry e38a1717b, Segre, give_up masurium⟨xray_lines_observed⟩
- entry ec5edbb91, Segre, give_up masurium⟨occurs_in_nature⟩


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
