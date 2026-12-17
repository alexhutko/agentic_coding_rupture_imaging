# BP sources without smearing

**In development.** This deconvolution takes the smearing out of a backprojection (BP) image. One source does not make a point in a BP image. The array and the 10 s time window smear it into a stripe that moves across the map for many seconds. A strong source can also hide a weaker one that radiates at the same time. This step removes the smearing and keeps the sources.

![Known ruptures, and what each method makes of them](deconvolution/known-ruptures.png)

*Synthetic ruptures with the real stations, realistic noise, scattered waves and P-time errors. Circles are sources, colored by time. **Right:** share of the dots that are at a true source at the right time. **Found:** share of the true sources that have a dot.*

**On real earthquakes:** [compared with BP, MUSIC and CS on 2,379 arrays, with examples](../validation/bp-without-smearing/README.md)

## How it works

The idea comes from Yao, Shearer and Gerstoft (2012), who removed the waveforms of the strongest sources of the 2011 Tohoku earthquake from the seismograms, one after another. [Paper](https://doi.org/10.1111/j.1365-246X.2012.05541.x)

1. Find the strongest source in the image, in space and time.
2. Stack the P waves that left this point at this time. The stack is the waveform of the source.
3. Subtract 20% of this waveform from every seismogram, make the image again, and repeat until the strongest source left is below 3% of the first one.

The whole stripe belongs to one waveform, so it disappears with it. The result is a list of sources: where, when, how strong, and how well the stations agree on the waveform.

**The agreement decides which dots are kept.** It is the mean correlation of the stations with the waveform of the source. In real earthquakes, arrays in other directions confirm about 80% of the dots with the best agreement, and fewer than 30% of those with the poorest.

## Use it

```
python codes/compare_imaging.py EVENT ARRAY --out FOLDER --deconvolve
```

This writes one more table, `*_deconvolved.tsv`, with the time, place, strength and agreement of every dot. The column `kept` is 1 for the dots that pass the limits below. A typical array takes 10 to 60 s on one CPU, and an M9 several minutes.

| Dial | Value | What it does |
|---|---:|---|
| Share removed each time | 0.2 | Larger is faster and gives a few more false dots |
| Half length of the waveform | 3 s | Shorter finds more dots, longer finds fewer and surer ones |
| Largest time shift of a station | 0.4 s | Allows for P-time errors away from the hypocenter |
| Least agreement of a dot | 0.7 | The most important dial. 0.65 gives more dots, and fewer of them are confirmed |
| Least strength of a dot | 5% | Share of the strongest dot |
| Least strength nearby | 2% | Share of the whole rupture within 1.5 smearing radii, against scattered single dots |

## Limits

- The map cannot be better than the P times. Away from the hypocenter, dots can be off by 10 to 30 km, as in every BP image.
- Two sources closer than about one smearing radius (typically 10 to 20 km) and 2 s stay one dot.
- The strength is that of P waves from 0.25 to 1 Hz. It is not slip or moment.
- A small or narrow array still gives a poor image. Use arrays of [grade A or B](grades.md).

**Why not subtract the ARF from the image?** That was tested too, in full and tapered (the CLEAN method of radio astronomy, Högbom 1974), and so was Richardson–Lucy deconvolution of the image (Richardson 1972, Lucy 1974). [References](../REFERENCES.md#removing-the-smearing-from-bp-images) They find fewer sources and give more false ones, because the real smearing depends on how each station recorded each source. The ARF assumes that all stations recorded the same waveform.

[The program](../codes/deconvolution.py) · [BP guide](backprojection.md) · [Print this guide](../pdfs/guides/deconvolution.pdf)
