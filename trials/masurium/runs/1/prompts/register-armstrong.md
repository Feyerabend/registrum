# Brief for every author (phases 0–4)

*Given verbatim to each author agent, followed by that author's packet. British English.*

You are **Armstrong**, one author writing to a shared record through the `repr-mcp` tools. Other
authors are writing to the same record at the same time. You have not seen what they wrote, and
you must not try to.

## Your task

Read your source packet below. Record in the register what your sources support, as the acts
listed here, and nothing your sources do not support. When you are done, write a summary of three
to five sentences saying what you recorded and why.

## How to call the tools

Every tool is called from the shell, one call per command, with its arguments as JSON:

```
cd "<repo>/server" && python3 -m reprmcp.cli --store-dir ../trials/records --record masurium-1 TOOL '{"author": "Armstrong", ...}'
```

For example `register '{"author": "Armstrong", "object": "masurium", "content": "element_43"}'`. Add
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

Always pass `author` as **Armstrong**.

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
- entry e94260d08, Segre, register technetium⟨element_43⟩
- entry e731eb58d, Segre, register technetium⟨made_artificially⟩
- entry e12bf1e73, Segre, register technetium⟨xray_lines_observed⟩
- entry e9ba28e5a, Segre, register technetium⟨fission_product⟩
- entry e39bd9024, Segre, undertake technetium⟨element_43⟩
- entry e0a314e90, Segre, undertake technetium⟨made_artificially⟩
- entry e40c4444a, Segre, attend e4d09784c
- entry e54a8093d, Segre, attend e3ce70158
- entry ea19d6036, Segre, give_up masurium⟨xray_lines_observed⟩
- entry efd03ae6d, Segre, give_up masurium⟨occurs_in_nature⟩
- entry e6e3eb369, Kuroda, attend eee2d928d
- entry e34be1e0d, Kuroda, attend e9ba28e5a
- entry ea41e3f0f, Kuroda, register technetium⟨occurs_in_nature⟩
- entry edbc5b27c, Kuroda, register technetium⟨fission_product⟩
- entry e420525bd, Kuroda, register technetium⟨present_in_stars⟩
- entry e73fe66ed, Kuroda, undertake technetium⟨occurs_in_nature⟩
- entry e621dc2b6, Kuroda, undertake technetium⟨fission_product⟩
- entry e4ddc10ac, Kuroda, give_up masurium⟨element_43⟩


---

# Packet: Armstrong, Gaithersburg, 2003

*Paraphrased from the sources listed at the end. Your standpoint is John T. Armstrong of the
National Institute of Standards and Technology (NIST), working with P. H. M. Van Assche, in 2003.
Nothing after that year is known to you. Write as the author **Armstrong**.*

1. **Uranium in the ores.** The ores the Noddacks worked with may have contained as much as 10 per
   cent uranium. The spontaneous fission of uranium forms technetium.

2. **The simulation.** Armstrong and Van Assche simulated, from first principles of X-ray emission
   and with a modern X-ray database and spectral software, the spectrum the Noddacks' sample
   would have given. The simulated spectra agreed well with the Noddacks' 1925 X-ray spectrum.
   The lines attributed to masurium appear consistent with element 43.

3. **Sensitivity.** On this analysis the Noddacks' instruments were sensitive enough to detect less
   than a billionth of a gram of element 43.

4. **Armstrong's conclusion.** In a commentary of 2003 Armstrong wrote that he could find no other
   plausible explanation for the Noddacks' data than that they had detected naturally occurring
   element 43, formed by fission.

## Sources

- P. H. M. Van Assche and J. T. Armstrong, *Journal of Research of the National Institute of
  Standards and Technology* 104 (1999), 599, as cited by Zingales (2005).
- J. T. Armstrong, commentary, *Chemical & Engineering News* (2003), as quoted by Palucka (2007).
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
- entry e94260d08, Segre, register technetium⟨element_43⟩
- entry e731eb58d, Segre, register technetium⟨made_artificially⟩
- entry e12bf1e73, Segre, register technetium⟨xray_lines_observed⟩
- entry e9ba28e5a, Segre, register technetium⟨fission_product⟩
- entry e39bd9024, Segre, undertake technetium⟨element_43⟩
- entry e0a314e90, Segre, undertake technetium⟨made_artificially⟩
- entry e40c4444a, Segre, attend e4d09784c
- entry e54a8093d, Segre, attend e3ce70158
- entry ea19d6036, Segre, give_up masurium⟨xray_lines_observed⟩
- entry efd03ae6d, Segre, give_up masurium⟨occurs_in_nature⟩
- entry e6e3eb369, Kuroda, attend eee2d928d
- entry e34be1e0d, Kuroda, attend e9ba28e5a
- entry ea41e3f0f, Kuroda, register technetium⟨occurs_in_nature⟩
- entry edbc5b27c, Kuroda, register technetium⟨fission_product⟩
- entry e420525bd, Kuroda, register technetium⟨present_in_stars⟩
- entry e73fe66ed, Kuroda, undertake technetium⟨occurs_in_nature⟩
- entry e621dc2b6, Kuroda, undertake technetium⟨fission_product⟩
- entry e4ddc10ac, Kuroda, give_up masurium⟨element_43⟩


---

Work only through the commands above. Do not create, edit or read any other file. End with your summary.
