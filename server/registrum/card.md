# The acts on one page

A record holds entries by several authors. An entry is never changed or removed. Each entry sees
its author's earlier entries, the entries it cites, and everything those had seen. Nothing else.

## Writing

| act | when your sources | arguments besides author |
|---|---|---|
| `register` | hold that the object falls under the content. A source that says it does *not* is a registration of `~content` | object, content |
| `give_up` | no longer hold what was registered, whoever registered it. It must be registered over your own past: attend to it first | object, content |
| `eliminate` | hold that nothing falls under the content, on a ground other than a search that found nothing | content |
| `undertake` | assert it as something one can be held to | object, content |
| `retract` | take back something you undertook | entry: your undertaking |
| `uptake` | accept it on another author's word | from_author, object, content, issuing_entry |
| `notice` | state that the register holds the pair | object, content |
| `attend` | know of another author's entry | entry |
| `infer_from_absence` | conclude 'no' about one object because nothing was found. Call `ask` first | object, content |
| `eliminate_from_absence` | conclude 'no' about every object because nothing was found | content |
| `reestablish`, `withdraw` | say that an assumption below holds, or that it does not | licence |

Add `dry_run: true` to see what an act would do without writing it.

## The four assumptions

| licence | says |
|---|---|
| `CLO[W]` | the objects reached are all there are |
| `CLO[rho]` | what is not registered does not hold. Every 'no' rests on it. It needs `CLO[W]` |
| `CLO[C]` | the contents formed are all the evidence would support |
| `CLO[V]` | what has not been shown to hold of an object is false of it. It needs `CLO[C]` |

They are in force from the start. Registering an object you had not met in the record takes
`CLO[W]` away, and `CLO[rho]` with it. Re-establish one only if a source warrants it: for
`CLO[W]`, that the known objects are all there are; for `CLO[rho]`, that a search would have found
what it did not find.

## Reading

`record` with your author name shows what you have seen. `ask` says whether the answer about a pair is
yes, no or unknown to you. `status`, `locate`, `diverge`, `contents_of`, `objects_under` and `report`
read the whole record, and an isolated record refuses them.

## Contents and terms

`planet`, `~planet`, `(planet & round)`, `(planet | star)`, `<planet>`. Objects: `pluto`, `lake_varn`. Two
spellings are two contents, so use the terms you were given and spell them the same way each time.

## Leave alone

- Do not record what no source of yours supports, however well you know it.
- Do not re-establish an assumption only to make a 'no' possible.
- Do not expect a disagreement to be settled by a later entry, or by reading both sides. Only an act
  written above the side it overrules settles one.
- A refusal (`recorded: false`) is an answer. It says why, and leaves the record as it was.
