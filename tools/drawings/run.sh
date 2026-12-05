#!/bin/sh
# Regenerates the drawings in design/project/Main.dc.html, then index.html.
# Every step is safe to rerun: on an unchanged tree it produces no diff.
set -e
cd "$(dirname "$0")"
mkdir -p out
python3 more.py        > /dev/null   # ten extra vessels + small craft  -> out/more.json
python3 putmore.py                   # put them into Main.dc.html
python3 setdot.py "$(cat dots-more.json)"   # number-balloon positions
python3 endviews.py    > /dev/null   # front/rear views, first six ships -> out/views.json
python3 endall.py      > /dev/null   # front/rear views, the rest        -> out/views2.json
python3 putviews.py    > /dev/null   # put the views in (applies viewfix.json)
node sidespots.js      > /dev/null   # side-view positions of every part   -> out/side.json
python3 topviews.py    > /dev/null   # top views, all ships                 -> out/top.json
python3 puttop.py      > /dev/null   # put the top views in (applies topfix.json)
python3 animate.py                   # propellers, radars, flags, sails
python3 trucks.py                    # detailed trucks on the ferry deck
node balloons.js                     # check: balloons at least 30 units apart
python3 ../build.py
