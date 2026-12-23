# Caught Red-Pawed — The Guilty Dog Christmas Picture

Entry for the make.fun contest "Caught Red-Pawed: The Guilty Dog Christmas
Picture Contest" (free, $2).

One funny picture: a dog caught beside a ruined Christmas dinner, both front
paws raised and literally red with cranberry sauce, sauce on his nose and
chin, a tilted halo, whistling with his eyes rolled away — insisting
"IT WASN'T ME." in front of a picked-clean turkey carcass, a tipped gravy
boat, spilled cranberry, scattered peas, and red paw-prints across the cloth.

## Run

```sh
python3 main.py
```

Writes one 1024×1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output`, fallback `./entry.png`).

Python standard library only, fully deterministic (byte-identical on every
run), no external assets — everything is drawn in code at 2× and
box-downsampled for clean edges. Three candidate concepts are documented in
the `main.py` docstring; the sharpest was drawn.

## License

MIT — see `LICENSE`.
