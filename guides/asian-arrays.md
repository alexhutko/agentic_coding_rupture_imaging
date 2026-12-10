# Broadband waveform access in Asia

Which broadband stations in Asia can anyone download today? We asked the data centers for short test records and counted only stations that returned a real signal.

![Permanent broadband stations across Asia. Red circles show 287 FDSN sites and green triangles show 73 F-net sites, with insets for Japan, South Korea and Taiwan.](figures/asian-permanent-broadband-stations.png)

**Figure 1.** Red circles are 287 stations that returned a vertical seismogram through the FDSN data centers. Green triangles are 73 stations of Japan's F-net, whose traces are visible on its website. Downloading F-net data needs a free registration. [Station list and dates](figures/asian-permanent-broadband-stations.tsv) · [Print version](figures/asian-permanent-broadband-stations.pdf) · [F-net data and credit](https://doi.org/10.17598/NIED.0005) · [Natural Earth](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/)

## How many stations returned data?

We asked for one minute, 00:00–00:01 UTC, on six days:

| Year | January 15 | July 15 |
|---|---:|---:|
| 2024 | 244 | 239 |
| 2025 | 250 | 252 |
| 2026 | 223 | 203 |

**144 stations returned a signal all six times.** Each station counts once, even if it has several channels or codes. We included only permanent networks, and only stations still listed more than three years after they opened. One more station returned the same constant value every time, so it is left out.

Two limits of this test: the Turkish data center KOERI did not answer in time, so Türkiye is incomplete. We did not measure how quickly data become available after an earthquake. [EarthScope](https://service.earthscope.org/irisws/fedcatalog/1/) · [EIDA](https://www.orfeus-eu.org/data/eida/webservices/routing/) · [FDSN permanent networks](https://www.fdsn.org/networks/?permanent=1)

| Country or region | Stations that returned data |
|---|---|
| China | 11, and one in Hong Kong |
| India | Shillong, Minicoy and Port Blair |
| Japan | 23, besides F-net |

In the station list, `samples` means a real signal, `flat` means constant values, `trace` marks the F-net minute we looked at, and a dash means not confirmed. [Beijing example](https://service.earthscope.org/fdsnws/dataselect/1/query?net=IC&sta=BJT&loc=00&cha=BHZ&starttime=2025-01-15T00:00:00&endtime=2025-01-15T00:01:00) · [F-net example](https://www.fnet.bosai.go.jp/waveform/view_hourly.php?plot=hourly&tm=2026071509&code=ABU&LANG=en)

## Taiwan and the regional P arrays

**Taiwan's BATS network is open to everyone.** For July 15, 2025, EarthScope returned complete BHZ records for KMNB, NACB, SSLB, TPUB, TWGB, YHNB and YULB. The HHZ channels of the network had no data for that minute. We found these stations only because we tried BHZ after HHZ. Eight stations of the TQ network and IU.TATO also returned data.

Academia Sinica reported 36 permanent BATS stations in December 2025 and has a public website for its waveforms. We could not reach its direct FDSN service from our computer, because the security certificate failed and the other listed address did not exist. [Academia Sinica data center](https://www.fdsn.org/datacenters/detail/IESDMC/) · [TW network DOI](https://doi.org/10.7914/SN/TW) · [Operator's December 2025 account](https://tec.earth.sinica.edu.tw/publication/newsletter/html/202512/50_07.html) · [July station results](../validation/regional-arrays/TW/BATS_2025_07_15.tsv)

![Five regional arrays with observed P records](../validation/regional-arrays/Regional_arrays_M7.8_and_larger.png)

**Examples of regional arrays.** The Japan–Korea array kept 11 stations for the 2026 M7.8 Ende earthquake, seven of them from the Japan Meteorological Agency. For the M7.8 Kaikōura earthquake it kept 16, including KG.TJN in South Korea. The Taiwan, Caribbean, Southeast Asian and West Asian panels show earthquakes of M7.8–8.8. [Station counts, images and the Taiwan band test](../validation/regional-arrays/README.md) · [Print this guide](../pdfs/guides/asian-arrays.pdf)
