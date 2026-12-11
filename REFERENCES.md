# Sources and acknowledgments

## Earthquake catalog and seismograms

U.S. Geological Survey (2017), *Advanced National Seismic System Comprehensive Catalog of Earthquake Events and Products*. Hypocenters, origin times, magnitudes and identifiers in the 401-event selection come from a ComCat snapshot taken on 1 December 2026. The frozen table preserves the origin and revision used even if the online record changes. [ComCat dataset](https://doi.org/10.5066/F7MS3QZH) · [Frozen event table](catalog/events.csv)

Credit the networks that recorded the seismograms used in each image. Every published catalog event has a station roster and a network table with the registered dataset name, DOI when assigned, and the deployment active on the earthquake date. The three development comparisons also give network credits for the frozen station sets. EarthScope and the European Integrated Data Archive provided access through the federation. FDSN maintains the network registry and citation service. [Catalog event pages](catalog_results/README.md) · [Wenchuan networks](reference_results/2008_05_12_M7.9_Wenchuan_usp000g650/Network_credits.md) · [Kaikōura networks](reference_results/2016_11_13_M7.8_Amberley_New_Zealand_us1000778i/Network_credits.md) · [Palu networks](reference_results/2018_09_28_M7.5_Palu_us1000h3p4/Network_credits.md) · [FDSN network citations](https://www.fdsn.org/networks/citation/) · [Federated downloads](guides/data-acquisition.md)

The validation index identifies the recording networks behind the published station tables. It includes each network represented in any tested station selection, counts each station once per table and gives the table filename and date. The Japan geometry entry describes the one-minute coverage check on 1 June 2025. The Rat Islands entry credits the networks in EarthScope’s comparison roster. Blank DOI fields mean that no unique registered DOI could be assigned. The Wenchuan sampling test retained WM.AVE in May 2008, before the registry start date of January 2009 for the Western Mediterranean Seismic Network. Its channel identifier is preserved without assigning the later deployment’s DOI. The FDSN records were consulted on 3 December 2026 UTC. [Validation network citations](validation/network_citations.tsv)

## Conventional backprojection

- Ishii, M., P. M. Shearer, H. Houston and J. E. Vidale (2005). The authors imaged the extent and duration of the Sumatra–Andaman rupture by backprojecting teleseismic P waves from Hi-net. This is the scientific basis for tracking coherent P radiation across a source grid. [Nature paper](https://doi.org/10.1038/nature03675)
- VanDecar, J. C., and R. S. Crosson (1990). Determination of teleseismic relative phase arrival times using multi-channel cross-correlation and least squares, *Bulletin of the Seismological Society of America*, 80, 150–169. The alignment here uses pairwise delays and adds its own station selection and broadband onset checks. [VanDecar’s account of the method, chapter 3](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39) · [Crosson and Creager’s 1990 publication list, p. 3](https://assets.pnsn.org/legacy_reports/Sum90/Earthquake_Hazard_Sum_1990a.pdf#page=3)
- Muirhead, K. J., and R. Datt (1976). The signed Nth-root process for seismic array data underlies the nonlinear stack used alongside the linear beam. [Original article](https://doi.org/10.1111/j.1365-246X.1976.tb01269.x)
- Kennett, B. L. N., and E. R. Engdahl (1991) provide the iasp91 reference model. The travel-time calculation uses ObsPy’s implementation of TauP. [iasp91](https://doi.org/10.1111/j.1365-246X.1991.tb06724.x) · [Crotwell, Owens and Ritsema (1999), TauP](https://doi.org/10.1785/gssrl.70.2.154) · [Beyreuther et al. (2010), ObsPy](https://doi.org/10.1785/gssrl.81.3.530)

**EarthScope comparisons.** The IRIS Data Management Center Data Products Team developed the reference backprojection software and produced the archived beams used for comparison. Cite the software when referring to its algorithm and the data product when using its station lists or peak histories. The comparison figures were drawn here from those files. The project’s Python backprojection derives from the investigator-supplied Backprojection implementation. Array selection, numerical experiments and measured offsets are documented with their individual results. [IRIS DMC software DOI](https://doi.org/10.17611/dp/bp.code.1) · [Pinned code](https://github.com/iris-edu/backprojection/tree/f435643bb1be3387d273dae7b6e7ba22bca16eb2) · [BackProjection data product DOI](https://doi.org/10.17611/dp/bp.1) · [Trabant et al. (2012), IRIS DMC data products](https://doi.org/10.1785/0220120032)

## MUSIC and the authors’ example data

Schmidt (1986) introduced the MUSIC signal-subspace estimator. Meng, Inbal and Ampuero (2011) applied it to the Tohoku rupture. Bao et al. (2019) reported early and persistent supershear rupture at Palu. Cite these authors for those results. The reference calculations here and their limitations are reported separately. [Schmidt (1986)](https://doi.org/10.1109/TAP.1986.1143830) · [Meng, Inbal and Ampuero (2011)](https://doi.org/10.1029/2011GL048118) · [Bao et al. (2019)](https://doi.org/10.1038/s41561-018-0297-z)

Lingsen Meng, Han Bao and Tian Feng distribute MUSICBP, including the SAC examples, their saved Palu alignment and the conventional beam used for comparison. The observations came from the recording networks. The MUSIC reference page identifies the networks retained in each reference calculation and credits the authors’ archived inputs separately. [Pinned MUSICBP release and tutorial](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [Authors’ citation file](https://github.com/lsmeng/MUSICBP/blob/3c415db41fcb7e478e9c440676b8b7936c97afa5/CITATION.cff) · [Reference reductions and station credits](validation/music-reference/README.md)

## Compressive-sensing backprojection

Yao, Gerstoft, Shearer and Mecklenbräuker (2011) introduced the Tohoku spectral inversion. Yin, Denolle and Yao (2018) developed adaptive gridding and tested reference-source adjustment at Illapel. Jiuxun Yin released the MATLAB implementation of adaptive gridding and the Tohoku waveforms. [Original method](https://doi.org/10.1029/2011GL049223) · [Illapel paper](https://doi.org/10.1002/2017JB014265) · [Author’s code and data](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a)

Yin and Denolle (2019) examined how aperture and frequency affect rupture-front resolution. Their 2021 study gives observed frequency-dependent radiation contours for Tohoku, Gorkha and Illapel. [Kinematic tests](https://doi.org/10.1093/gji/ggz048) · [Observed contours](https://doi.org/10.1029/2021AV000413) · [Reference comparisons and station overlap](validation/compressive-sensing/author-reference.md)

## Removing the smearing from BP images

Yao, Shearer and Gerstoft (2012) removed the waveforms of the strongest sources from the seismograms, one after another, for the 2011 Tohoku earthquake (subevent signal stripping). The [deconvolution](guides/deconvolution.md) follows this idea, removes a fifth of a waveform in each round, and keeps a source only if the stations agree on its waveform. [Paper](https://doi.org/10.1111/j.1365-246X.2012.05541.x)

Two methods that work on the image were tested for comparison. Högbom (1974) introduced CLEAN, the repeated subtraction of the image of one point, in radio astronomy. Richardson (1972) and Lucy (1974) introduced the iterative deconvolution named after them. Wang, Takeuchi, Kawakatsu and Mori (2016) deconvolved BP images of the 2001 Kunlun earthquake with the image of an aftershock. [Högbom](https://ui.adsabs.harvard.edu/abs/1974A%26AS...15..417H) · [Richardson](https://doi.org/10.1364/JOSA.62.000055) · [Lucy](https://doi.org/10.1086/111605) · [Wang et al.](https://doi.org/10.1016/j.epsl.2016.05.051)

## Cartography

The station and source maps use Natural Earth coastlines at 1:110 million and 1:10 million. Trench coordinates come from the file distributed with the IRIS DMC backprojection release. The brown-to-purple beam-power palette follows the presentation of Lay, Ye, Ammon, Dunham and Koper (2016). [Natural Earth vectors](https://github.com/nvkelso/natural-earth-vector/tree/ca96624a56bd078437bca8184e78163e5039ad19/geojson) · [IRIS DMC license](map_data/LICENSE-IRIS-DMC) · [IRIS DMC trench file](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/assets/global_trenches_AV.txt) · [Lay et al. (2016)](https://doi.org/10.1002/2016GL069931)


## Gorkha and Tohoku array comparisons

Koper, K. D., Hutko, A. R. and Lay, T. (2011). Along-dip variation of teleseismic short-period radiation from the 11 March 2011 Tohoku earthquake. *Geophysical Research Letters*. Their frequency-band comparison used North American P waves. The present Alaska station selections, pulse times and point-source widths are tabulated separately. [Article](https://doi.org/10.1029/2011GL049689) · [Alaska measurements](validation/tohoku-alaska/README.md)

- Meng, L., Zhang, A. and Yagi, Y. (2016). Improving back projection imaging with a novel physics-based aftershock calibration approach. A case study of the 2015 Gorkha earthquake. *Geophysical Research Letters*. [Article](https://doi.org/10.1002/2015GL067034)
- Zhang and colleagues (2016). Multiarray rupture imaging of the devastating 2015 Gorkha, Nepal, earthquake sequence. *Geophysical Research Letters*. [Article](https://doi.org/10.1002/2015GL066657)
- Meng, L., Inbal, A. and Ampuero, J.-P. (2011). A window into the complexity of the dynamic rupture of the 2011 Mw 9 Tohoku-Oki earthquake. *Geophysical Research Letters*. [Article](https://doi.org/10.1029/2011GL048118)

## Common-station rupture images and aftershock calibration

- Xu, Y., K. D. Koper, O. Sufri, L. Zhu and A. R. Hutko (2009) imaged Wenchuan with multiple teleseismic arrays and examined the relation between P coherence and aperture. [Article](https://doi.org/10.1029/2008GC002335)
- Meng, L., J.-P. Ampuero, J. Stock, Z. Duputel, Y. Luo and V. C. Tsai (2012) imaged branching during the M8.6 Wharton Basin mainshock with European and Japanese stations. [Science paper](https://doi.org/10.1126/science.1224030)
- Meng, L., J.-P. Ampuero, Y. Luo, W. Wu and S. Ni (2012) described the reference-window approach to apparent source migration during BP. [Article](https://doi.org/10.5047/eps.2012.05.010)
- Xu, L. and colleagues (2024) provide Noto apparent and catalog positions in supplementary Table S2. Meng, Zhang and Yagi (2016) provide the Gorkha pairs in supplementary Table S1. The UCLA SEBP branch maintained by Xu, Bao and Meng supplies the Maduo waveform examples and calibration routines. [Noto paper](https://doi.org/10.1126/science.adp0493) · [Noto dataset](https://doi.org/10.5281/zenodo.12786109) · [Gorkha paper](https://doi.org/10.1002/2015GL067034) · [SEBP workshop](https://github.com/lsmeng/MUSICBP/tree/26ca07aa73cc9602a7f7b90737ecee8ca2b1ea5c)
- Fan, W. and P. M. Shearer (2017) examined spatial uncertainties using independently located M6 earthquakes. [Article](https://doi.org/10.1002/2017JB014495)

The six comparison pages link directly to the recording-network citations for each event. Station tables list the channels used in each reduction. [Six-earthquake comparisons](paper/comparisons/README.md)

## Interpreting relative rupture paths and finding Asian waveforms

- Meng and colleagues discuss the relationship between high-frequency radiation and the MUSIC pseudospectrum. Tsai and colleagues give a distinct long-period multiple-CMT estimate of seismic moment. [MUSIC and high-frequency radiation](https://doi.org/10.1029/2011JB008702) · [Multiple-CMT inversion](https://doi.org/10.1029/2005GL023813)
- The Vanuatu tutorial uses the Northeast China Extended Seismic Array (YP, 2009–2011). Waveforms and station responses are credited to the network. JMA, NIED, BATS and India’s NCS offer different coverage and access arrangements. [NECESSArray](https://doi.org/10.7914/SN/YP_2009) · [Event-specific access tests and primary archive links](guides/asian-arrays.md)

## Long-period moment tensors

- Tsai, V. C., M. Nettles, G. Ekström and A. M. Dziewonski (2005). Five centroid moment tensors describe the 2004 Sumatra–Andaman rupture. Tables 1 and 2 supply the locations, times, mechanisms and moments in the forward calculation here. [Paper](https://doi.org/10.1029/2005GL023813)
- Duputel, Z., H. Kanamori, V. C. Tsai, L. Rivera, L. Meng, J.-P. Ampuero and J. Stock (2012). The W-phase inversion in section 5 gives an independent two-source model of the 2012 Wharton Basin rupture. [Paper](https://doi.org/10.1016/j.epsl.2012.07.017)
- Duputel, Z. and L. Rivera (2017). Their four-source Kaikōura model combines long-period seismograms, mapped faulting and 3-D Green functions. The supplementary tables give the parameters tested here. [Paper](https://doi.org/10.1016/j.pepi.2017.02.004) · [Supplement](https://ars.els-cdn.com/content/image/1-s2.0-S0031920117300195-mmc1.pdf)
- Duputel, Z., L. Rivera, H. Kanamori and G. Hayes (2012), *W phase source inversion for moderate to large earthquakes (1990–2010)*. The [W-phase magnitude](guides/wphase.md) uses their periods for each magnitude and their search for the source position. [Paper](https://doi.org/10.1111/j.1365-246X.2012.05419.x)
- Nealy, J. L. and G. P. Hayes (2015), *Double point source W-phase inversion: Real-time implementation and automated model selection*. Their statistical test between one and two sources was tried, based on the abstract, and not used. [Paper](https://doi.org/10.1016/j.pepi.2015.09.005)
- Clinton, J. F., E. Hauksson and K. Solanki (2006) give the limits for a good, decent and poor fit. [Paper](https://doi.org/10.1785/0120050241)
- Ekström, G., M. Nettles and A. M. Dziewoński (2012) describe the Global CMT catalog, used only to check the source positions. [Paper](https://doi.org/10.1016/j.pepi.2012.04.002)
- Kanamori, H. and L. Rivera (2008) describe W-phase source inversion. Dziewonski and Anderson (1981) provide PREM. Wang, Heimann, Zhang, Wang and Dahm (2017) describe QSSP, used here to calculate displacement in isotropic, self-gravitating PREM. [W phase](https://doi.org/10.1111/j.1365-246X.2008.03887.x) · [PREM](https://doi.org/10.1016/0031-9201%2881%2990046-7) · [QSSP paper](https://doi.org/10.1093/gji/ggx259) · [QSSP source used](https://github.com/pyrocko/fomosto-qssp2017/tree/0b663dcf78ebd451e2c2fb754aaf3879d4901ade)
- The Global CMT Project supplied the reference tensors, centroid times, depths and half durations. The network operators supplied the original seismograms and instrument responses. [Global CMT catalog and citation](https://www.globalcmt.org/CMTcite.html) · [Reference tensors used here](validation/multi-cmt/global_cmt.tsv) · [Network credits](validation/multi-cmt/networks.md)

- Yue, H. and T. Lay (2020) used teleseismic broadband body waves for multiple-point-source inversions, including seven subevents at Wenchuan. Figure 4 and Table S1 give the Wenchuan subevents. Table 3 compares the source counts and moments across earthquakes. [Paper](https://doi.org/10.1029/2019JB018601)
- Institute of Earth Sciences, Academia Sinica (1996), *Broadband Array in Taiwan for Seismology*. Credit the TW network for its seismograms, including those served by EarthScope. [Network DOI](https://doi.org/10.7914/SN/TW) · [Operator’s data center](https://www.fdsn.org/networks/detail/TW/)
