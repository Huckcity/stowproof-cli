# Stowproof command line

Plan container, truck and pallet loads from a CSV or JSON file, on Windows, macOS and Linux. The
same engine as the [Stowproof planner](https://stowproof.com/app/): block-building search over
maximal empty spaces, every plan checked box by box (inside the walls, no overlaps, the support
rule, nothing on a box that can't carry, payload, delivery order) before it is written.

**Download:** [latest release](https://github.com/Huckcity/stowproof-cli/releases/latest)
(Linux x86-64 and ARM64, static; macOS Apple silicon and Intel; Windows x86-64).

```console
$ stowproof plan examples/order.csv --container 40hc -o plan.json --csv loading-list.csv
1 container · 140 of 140 boxes loaded · 37.0% of the space used · verified
   1. 40ft high cube container      140 boxes   37.0%      4920 kg  loaded to 5600 mm

$ stowproof verify plan.json
verified: 140 boxes, no overlaps, inside the walls, every rule kept
```

CSV columns: `name,length,width,height,quantity[,weight,rotation,stackable,stop,max_load]` (mm, kg;
rotation `any`/`upright`/`fixed`; stackable `yes`/`no`; stop = delivery stop, 1 unloaded first;
max_load = most kg a carton may carry on top, everything above it included).
`--container` takes `20gp`, `40gp`, `40hc`, `45hc`, `trailer`, `53ft`, `euro-pallet`,
`uk-pallet`, `us-pallet` or a size like `6000x2400x2400`. JSON jobs (see
[examples/job.json](examples/job.json)) can offer several container types with costs; the engine
picks the cheapest mix.

Palletise first (Pro): `stowproof plan order.csv --container 40hc --pallet euro --pallet-height 1800`
puts the cartons on pallets, groups identical pallets and loads them; anything too big for a pallet
goes in loose. Plans come out in loading order: back wall to door, each box after the boxes it rests on.

## Free and Pro

Without a key the command line keeps the free limits: one container, up to 12 item types, a
4-second search on one core, no delivery stops. A [Stowproof Pro](https://stowproof.com/pro/) key
(£149 once) lifts them: as many containers as the cargo needs, any number of item types, searches
as long as you like on every core.

```console
$ stowproof licence install SPP1.…
```

or set `STOWPROOF_LICENSE` (servers, CI). The key is checked offline.

## How good are the plans?

Tested on all 1,600 Bischoff–Ratcliff / Davies–Bischoff container problems and scored by an
independent checker against the best published results: see
[stowproof.com/benchmarks](https://stowproof.com/benchmarks/).

Documentation: [stowproof.com/docs/cli](https://stowproof.com/docs/cli/) ·
Support: support@stowproof.com · Made by ALGD LTD, Northern Ireland.
