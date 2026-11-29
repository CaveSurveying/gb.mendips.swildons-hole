# Photos and 3D models in the cave

Photos and 3D models (LiDAR scans) pinned to places in Swildon's, for the 3D
view: each is marked there, on the 3D view and the plan, and a route's steps
offer the ones near them. A photo opens over the view; a model opens on its
own, to turn round, or to stand inside at its station and look round.

They're listed in `caves.json`'s `media`. Add them with the helper, which
copies the file here and adds it there:

```bash
python3 -m tools.media places sump
```

```bash
python3 -m tools.media add photo ~/Desktop/IMG_1234.jpg --at "Sump 1" --title "Sump 1" --caption "The way on, from the airbell" --facing 160
```

```bash
python3 -m tools.media add scan ~/Desktop/old-grotto.glb --at "Old Grotto" --title "Old Grotto" --turn 35
```

```bash
python3 -m tools.media list
```

`--at` is a place name (`places` lists them, with their stations) or a survey
station: its full name, or its last parts (`TratmansToSump1.24.33`). The
helper checks it against the last build, so build first (see the main README).

## Underground

For each photo or scan, note **where you are**: the nearest named place or
survey station (a station tag, or something on the survey: "the bottom of the
20 ft Pot"). For a photo, if you can, **which way it faces** (a compass
bearing). For a scan, **start it standing at the station**, or note how far
and which way you are from it.

## After the trip

- **A photo**: any size; the helper makes it at most 2000 px across and leaves
  its EXIF out (which can hold where it was taken). With Pillow installed
  (`pip install pillow`) it does that on any computer; on a Mac without it,
  `sips` does.
- **A scan**: export it from the app (Polycam, Scaniverse and the like) as a
  **GLB**, in metres. It's placed at its station, the way it was scanned: its
  origin at the station, up as up. To line it up with the survey, build the
  3D view (`python3 -m tools.model3d`), open the model, and change its `turn`
  in `caves.json` (degrees, clockwise from above) until its passages follow
  the centreline. Keep it under about 25 MB (fewer triangles, smaller
  textures), or it's slow to open on a phone.
