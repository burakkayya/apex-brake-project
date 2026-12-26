"""85 araba: 17 gerçek gövde türü (TIP) × dünyanın donanımı. Her satır bir araba: tür, ölçü farkları, yüz (far, ızgara, stop), kanat, jant ve dünyaya özgü donanım.
Ortak işaret (hepsinde): arkada enerjiyle dolan ince ışık çizgisi ve disk biçimli rozet."""
from sac import *
W_, BEY_, KIZ, SAR, TUR = "#F2F4F7", "#E9ECF0", "#D8232A", "#F6C21C", "#F07A1C"
GRI, ANT, KOY = "#C9CED6", "#5A616B", "#2A2D33"
D = lambda c: r(c, DUZ)
M = lambda c: r(c, METAL)

# ---------------------------------------------------------------- gövde türleri: g = ölçüler, o = yüz ve donanım
#   far (tür, y, x0, x1, boy, eğim) · izg ızgara (tür, y0, y1, alt en, üst en, çıta) burun üstünden · ag alt hava girişi (tür, y0, y1, alt en, üst en, çıta) tampon altından
#   stop (tür, y, x0, x1, boy) ve en enerji çizgisi (y, en) kuyruk üstünden · pl plaka · egz uçlar · kan kanat · kapi sayı
TIP = {
"coupe": (dict(), dict(far=("ince", -.055, .46, .88, .095, .03), izg=("yatay", -.17, -.06, .36, .42, 3), ag=("petek", .03, .16, .60, .52, 14), stop=("L", -.115, .44, .90, .10), en=(-.075, .44), pl=-.33, egz=("cift", .52), kan=("ordek", .045))),
"kas": (dict(W=.965, zf=1.36, zr=-1.30, zon=2.26, zar=-2.22, omuz=[(-2.22, .90), (-1.4, .955), (-.6, .885), (.5, .875), (1.36, .87), (2.0, .81), (2.26, .775)], orta=[(-2.22, .93), (-1.4, .97), (0, .95), (.6, .955), (1.5, .91), (2.0, .85), (2.26, .80)],
    burun=dict(bow=.13, p=2.8, prof=[(.15, -.10), (.28, -.03), (.44, 0), (.62, .035), (.76, .01), (.80, -.03)]), kuyruk=dict(bow=.09, prof=[(.26, -.08), (.42, 0), (.62, .01), (.80, -.02), (.93, -.05)]), kose=(.12, .10), kaput=.028, kiris=.66,
    kabin=dict(z0=.60, t0=.00, t1=-.74, z1=-1.66, y=1.25, tw=.575, tepe_z=-.38, bow=.13, bowr=.09, cam=[(-1.02, .06, .16, 0)], ar_f=.84), koltuk=(.38, -.34, .34)),
    dict(far=("uc", -.115, .52, .88, .12, 0), izg=("petek", -.20, -.03, .50, .50, 12), ag=("yatay", .02, .13, .58, .54, 3), stop=("blok", -.13, .34, .86, .13), en=(-.13, .30), pl=-.36, egz=("dort", .52), kan=("ordek", .06), kapy=1.20)),
"hatch": (dict(zf=1.27, zr=-1.27, zon=2.03, zar=-1.94, omuz=[(-1.94, .93), (-1.27, .93), (0, .88), (1.27, .845), (1.8, .75), (2.03, .69)], orta=[(-1.94, .95), (0, .94), (.9, .925), (1.5, .85), (2.03, .705)], plan=[(-1.94, -.05), (-1.4, -.01), (0, 0), (1.5, -.012), (2.03, -.075)],
    burun=dict(bow=.22), kuyruk=dict(bow=.10, prof=[(.26, -.07), (.42, 0), (.62, .005), (.80, -.03), (.95, -.06)]),
    kabin=dict(z0=.92, t0=.26, t1=-1.46, z1=-1.85, y=1.335, tw=.60, tepe_z=-.25, rad=(.10, .6, .12), cam=[(-1.34, -.60, .05, 0), (-.52, .06)], bow=.17, bowr=.06, ar_f=.90), koltuk=(.42, -.02, .34)),
    dict(far=("L", -.055, .46, .88, .10, .03), izg=("yatay", -.15, -.06, .40, .44, 2), ag=("petek", .02, .17, .62, .50, 14), stop=("C", -.12, .52, .90, .12), en=(-.12, .50), pl=-.34, egz=("cift", .50), kan=("cati", {}), bagaj=False)),
"sedan": (dict(zar=-2.24, zon=2.18, kabin=dict(z0=.92, t0=.22, t1=-.92, z1=-1.60, y=1.30, tw=.58, tepe_z=-.32, cam=[(-1.10, -.46, .10, .02), (-.38, .06)]), koltuk=(.40, -.04, .34)),
    dict(far=("ince", -.06, .46, .88, .10, .03), izg=("dikey", -.20, -.05, .34, .40, 11), ag=("yatay", .03, .15, .62, .54, 3), stop=("ince", -.12, .44, .90, .11), en=(-.12, .42), pl=-.34, egz=("cift", .56), kan=("kapak", {}), kapi=2)),
"vagon": (dict(zar=-2.22, zon=2.14, omuz=[(-2.22, .92), (-1.33, .92), (0, .875), (1.33, .835), (1.85, .74), (2.14, .67)], orta=[(-2.22, .94), (0, .93), (.9, .91), (1.5, .83), (2.14, .685)], plan=[(-2.22, -.06), (-1.6, -.01), (0, 0), (1.6, -.015), (2.14, -.08)], kuyruk=dict(bow=.10, prof=[(.26, -.07), (.42, 0), (.62, .0), (.80, -.03), (.94, -.06)]),
    kabin=dict(z0=.94, t0=.24, t1=-1.74, z1=-2.12, y=1.34, yt=1.30, tw=.59, tepe_z=-.30, rad=(.10, .7, .10), cam=[(-1.76, -1.17, .06, .02), (-1.09, -.45, .02, 0), (-.37, .06)], bow=.17, bowr=.06, ar_f=.91), koltuk=(.42, -.02, .34)),
    dict(far=("ince", -.06, .46, .88, .10, .03), izg=("yatay", -.18, -.055, .36, .42, 4), ag=("petek", .03, .15, .62, .54, 14), stop=("L", -.13, .54, .90, .13), en=(-.10, .52), pl=-.36, egz=("cift", .54), kan=("cati", {}), kapi=2, bagaj=False)),
"suv": (dict(W=.975, r=.385, tw=.28, kemer=.05, zf=1.32, zr=-1.32, zon=2.10, zar=-2.10, alt=[(-2.1, .44), (-1.7, .30), (1.7, .28), (2.1, .38)], omuz=[(-2.1, 1.09), (-1.32, 1.09), (0, 1.05), (1.32, 1.02), (1.8, .95), (2.1, .88)], orta=[(-2.1, 1.11), (0, 1.12), (.9, 1.11), (1.5, 1.05), (2.1, .91)], plan=[(-2.1, -.06), (-1.5, -.01), (0, 0), (1.5, -.012), (2.1, -.075)],
    burun=dict(bow=.17, p=2.6, prof=[(.28, -.06), (.42, 0), (.64, .01), (.80, -.01), (.90, -.06)]), kuyruk=dict(bow=.10, prof=[(.36, -.06), (.52, 0), (.80, -.005), (1.0, -.04), (1.1, -.07)]), dudak=(.055, .012, KRB), etek=3,
    kabin=dict(z0=.98, t0=.36, t1=-1.40, z1=-1.96, y=1.545, tw=.60, tepe_z=-.20, rad=(.10, .6, .14), cam=[(-1.44, -.90, .12, .02), (-.82, -.22, .02, 0), (-.14, .06)], bow=.16, bowr=.07, ar_f=.90), koltuk=(.60, .08, .34)),
    dict(far=("ince", -.075, .46, .90, .10, .02), izg=("petek", -.24, -.07, .40, .46, 12), ag=("yatay", .05, .17, .58, .52, 3), stop=("L", -.16, .50, .90, .14), en=(-.115, .48), pl=-.36, egz=("cift", .56), kan=("cati", {}), kapi=2, bagaj=False)),
"jip": (dict(W=.955, r=.415, tw=.30, kemer=.065, zf=1.25, zr=-1.25, zon=1.92, zar=-1.94, ice=.006, kiris=.80, alt=[(-1.94, .58), (-1.6, .46), (1.6, .46), (1.92, .56)], omuz=[(-1.94, 1.16), (0, 1.16), (1.25, 1.15), (1.92, 1.12)], orta=[(-1.94, 1.17), (0, 1.18), (.8, 1.19), (1.92, 1.15)], plan=[(-1.94, -.03), (0, 0), (1.92, -.045)], sis_on=.0, sis_ar=.0, omuz_ic=.085, kose=(.10, .07),
    burun=dict(bow=.07, p=3, prof=[(.5, -.02), (.62, 0), (1.06, 0), (1.14, -.03)]), kuyruk=dict(bow=.03, prof=[(.5, -.02), (.62, 0), (1.1, 0), (1.17, -.01)]), dudak=(.085, .045, KRB), etek=2, taban_y=.55,
    kabin=dict(z0=.62, t0=.42, t1=-1.80, z1=-1.91, y=1.735, yt=1.725, tw=.735, tac=.035, tepe_z=-.4, rad=(.05, .3, .04), cam=[(-1.68, -.92, 0, 0), (-.82, -.22, 0, 0), (-.12, .02)], bow=.05, bowr=.02, ar_f=.92, alt_c=.045, ust_c=.06), koltuk=(.78, -.10, .36)),
    dict(far=("yuvarlak", -.13, .56, .80, .20, 0), izg=("dikey", -.23, -.05, .44, .44, 9), ag=None, stop=("dikey", -.20, .74, .86, .24), en=(-.115, .60), pl=None, egz=("sol", .60), kan=("cati", dict(c=.16, dus=.0)), kapi=2, bagaj=False, dudak_=False, dif=False)),
"pikap": (dict(W=.965, r=.41, tw=.29, kemer=.06, zf=1.32, zr=-1.36, zon=2.12, zar=-2.26, ice=.018, kiris=.72, alt=[(-2.26, .56), (-1.8, .42), (1.7, .40), (2.12, .50)], omuz=[(-2.26, 1.12), (-.8, 1.12), (0, 1.10), (1.32, 1.08), (1.8, 1.04), (2.12, .99)], orta=[(-2.26, 1.125), (0, 1.14), (.9, 1.16), (1.5, 1.12), (2.12, 1.02)], plan=[(-2.26, -.03), (0, 0), (1.6, -.01), (2.12, -.06)], omuz_ic=.09, kose=(.12, .06),
    burun=dict(bow=.10, p=2.8, prof=[(.42, -.05), (.56, 0), (.90, .01), (1.0, -.03)]), kuyruk=dict(bow=.02, prof=[(.5, -.02), (.62, 0), (1.1, 0)]), dudak=(.070, .030, KRB), taban_y=.52, kasa=(-2.20, -.80, .74),
    kabin=dict(z0=.94, t0=.50, t1=-.56, z1=-.66, y=1.66, yt=1.65, tw=.66, tac=.04, tepe_z=-.05, rad=(.08, .4, .05), cam=[(-.50, .06, 0, 0)], bow=.10, bowr=.02, ar_f=.90, alt_c=.04, ust_c=.05), koltuk=(.72, .10, .36)),
    dict(far=("kare", -.10, .52, .90, .14, 0), izg=("yatay", -.26, -.03, .48, .50, 4), ag=("yatay", .05, .13, .52, .52, 2), stop=("dikey", -.18, .78, .90, .26), en=(-.09, .62), pl=-.34, egz=("sol", .62), kan=("cati", dict(c=.15, dus=.0, z=-.52)), kapi=1, bagaj=False, dudak_=False, dif=False)),
"super": (dict(W=.985, zf=1.38, zr=-1.27, zon=2.20, zar=-2.12, r=.35, tw=.29, omuz=[(-2.12, .87), (-1.27, .915), (-.5, .80), (.6, .75), (1.38, .785), (1.9, .64), (2.2, .52)], orta=[(-2.12, .885), (-1.27, .915), (0, .80), (1.0, .735), (1.7, .64), (2.2, .525)], sis_ar=.040, plan=[(-2.12, -.07), (-1.5, -.01), (-.4, -.035), (.6, -.03), (1.5, -.015), (2.2, -.10)],
    burun=dict(bow=.30, p=2.2, prof=[(.15, -.02), (.22, .02), (.38, 0), (.46, -.05), (.53, -.10)]), kuyruk=dict(bow=.13, prof=[(.26, -.10), (.42, -.02), (.62, 0), (.80, .01), (.89, -.02)]),
    kabin=dict(z0=1.14, t0=.34, t1=-.30, z1=-1.28, y=1.115, tw=.52, tepe_z=.04, cam=[(-.50, .06, .12, 0)], bow=.20, ar_f=.80), koltuk=(.26, .08, .31)),
    dict(far=("ust", 1.72, .72), izg=None, ag=("petek", .02, .13, .30, .26, 8), yag=(.44, .82, .015, .16), stop=("ince", -.10, .40, .90, .06), en=(-.10, .38), pl=-.27, egz=("orta", 0), kan=("kapak", dict(w=.76)), agz=True)),
"hiper": (dict(W=.995, zf=1.38, zr=-1.30, zon=2.24, zar=-2.18, r=.355, tw=.30, omuz=[(-2.18, .82), (-1.3, .90), (-.5, .72), (.6, .69), (1.38, .80), (1.9, .62), (2.24, .44)], orta=[(-2.18, .80), (-1.3, .84), (0, .78), (1.0, .69), (1.38, .655), (1.8, .54), (2.24, .43)], sis_ar=.030, plan=[(-2.18, -.05), (-1.5, 0), (-.5, -.075), (.5, -.075), (1.38, 0), (2.24, -.09)],
    burun=dict(bow=.32, p=2.1, prof=[(.15, .02), (.22, .03), (.34, -.02), (.45, -.10)]), kuyruk=dict(bow=.12, prof=[(.26, -.12), (.42, -.04), (.62, 0), (.80, .02)]),
    kabin=dict(z0=1.16, t0=.36, t1=-.34, z1=-1.70, y=1.075, tw=.46, gen=.72, tepe_z=.06, rad=(.12, .6, .3), cam=[(-.62, .06, .10, 0)], bow=.24, bowr=.10, ar_f=.60), koltuk=(.24, .10, 0)),
    dict(far=("ust", 1.70, .74), izg=None, ag=("petek", .01, .11, .28, .22, 7), yag=(.40, .84, .01, .17), stop=("cift", -.12, .36, .90, .10), en=(-.12, .34), pl=-.27, egz=("orta", 0), kan=("kapak", dict(w=.80, aci=30, kalk=.10)), agz=True, kaput=False)),
"proto": (dict(W=1.0, zf=1.40, zr=-1.34, zon=2.30, zar=-2.24, r=.35, tw=.31, kemer=.035, omuz=[(-2.24, .74), (-1.34, .835), (-.55, .66), (.5, .60), (1.40, .82), (1.95, .60), (2.3, .36)], orta=[(-2.24, .62), (-1.34, .66), (-.4, .62), (.6, .58), (1.4, .585), (1.95, .46), (2.3, .33)], omuz_ic=.16, ice=.05, plan=[(-2.24, -.02), (-1.34, 0), (-.5, -.06), (.5, -.08), (1.40, 0), (2.3, -.06)], sis_on=0, sis_ar=0,
    burun=dict(bow=.26, p=2.4, prof=[(.15, .05), (.20, .04), (.30, -.04), (.38, -.12)]), kuyruk=dict(bow=.04, prof=[(.26, -.10), (.42, -.03), (.60, 0), (.75, .0)]),
    kabin=dict(z0=1.00, t0=.38, t1=-.26, z1=-1.55, y=1.055, tw=.31, gen=.46, tepe_z=.06, rad=(.14, .5, .4), cam=[(-.44, .06, .08, 0)], bow=.18, bowr=.04, ar_f=.60, tac=.035, ar_cam=False), koltuk=(.22, .04, 0)),
    dict(far=("ust", 1.93, .80, .17, .12), izg=None, ag=None, yag=None, stop=("dikey", -.13, .74, .92, .20), en=(-.09, .66), pl=None, egz=("orta", 0, .075), kan=("gt", dict(w=.90, y=.95, z=-2.14, c=.24, ikinci=True, ax=.28)), kaput=False, dudak_=.06, silecek=False, ayna=.02, kapi=0)),
"ark": (dict(W=.955, zf=1.20, zr=-1.20, zon=1.98, zar=-2.04, sis_ar=.050, sis_on=.018, omuz=[(-2.04, .78), (-1.5, .90), (-1.0, .92), (-.3, .87), (.5, .845), (1.20, .835), (1.6, .755), (1.98, .60)], orta=[(-2.04, .80), (-1.5, .97), (-1.0, 1.0), (0, .93), (.72, .885), (1.2, .765), (1.6, .68), (1.98, .585)],
    burun=dict(bow=.28, p=2.3, prof=[(.15, -.04), (.26, .01), (.44, 0), (.54, -.03), (.62, -.08)]), kuyruk=dict(bow=.22, p=2.4, prof=[(.26, -.08), (.42, 0), (.58, -.01), (.72, -.06), (.82, -.12)]),
    kabin=dict(z0=.80, t0=.20, t1=-.42, z1=-1.62, y=1.255, tw=.56, tepe_z=-.10, rad=(.12, .7, .5), cam=[(-.94, -.44, .10, .02), (-.37, .06)], bow=.17, bowr=.16, ar_f=.80), koltuk=(.38, -.06, .33)),
    dict(far=("yuv_ust", 1.52, .66, .20), izg=None, ag=("yatay", .02, .13, .34, .30, 3), yag=(.46, .80, .03, .15), stop=("ince", -.075, .40, .92, .075), en=(-.075, .38), pl=-.27, egz=("cift", .42), kan=("ordek", .07), mk=(-1.94, -1.70))),
"klasik": (dict(W=.935, r=.34, tw=.23, zf=1.30, zr=-1.22, zon=2.12, zar=-2.06, sis_ar=.045, sis_on=.03, ice=.05, kiris=.60, omuz_ic=.15, kose=(.24, .20), alt=[(-2.06, .32), (-1.6, .19), (1.7, .18), (2.12, .27)], omuz=[(-2.06, .74), (-1.6, .84), (-1.1, .885), (-.4, .82), (.5, .80), (1.25, .835), (1.7, .77), (2.12, .60)], orta=[(-2.06, .77), (-1.5, .90), (-.6, .89), (.5, .885), (1.2, .83), (1.7, .73), (2.12, .60)],
    burun=dict(bow=.26, p=2.2, prof=[(.26, -.09), (.38, -.01), (.48, 0), (.56, -.03), (.62, -.08)]), kuyruk=dict(bow=.22, p=2.2, prof=[(.32, -.08), (.44, 0), (.56, -.01), (.68, -.05), (.76, -.10)]), dudak=(.012, .010, B),
    kabin=dict(z0=.56, t0=.08, t1=-.62, z1=-1.56, y=1.20, tw=.53, tac=.06, tepe_z=-.26, rad=(.14, .6, .4), cam=[(-1.00, -.50, .14, .02), (-.44, .06)], bow=.16, bowr=.14, ar_f=.82), koltuk=(.36, -.26, .32)),
    dict(far=("yuvarlak", .005, .54, .74, .18, 0), izg=("yatay", -.165, -.045, .30, .36, 4), ag=None, stop=("yuvarlak", -.13, .46, .86, .11), en=(-.13, .40), pl=-.27, egz=("cift", .40), kan=("kapak", dict(w=.62, c=.14)), krom=KROM, dif=False, dudak_=False, tampon=True)),
"kutu": (dict(W=.955, zf=1.28, zr=-1.27, zon=2.10, zar=-2.12, ice=.012, kiris=.74, sis_on=.030, sis_ar=.036, omuz_ic=.075, kose=(.08, .06), omuz=[(-2.12, .90), (-1.2, .905), (0, .895), (1.28, .875), (2.10, .80)], orta=[(-2.12, .92), (-1.2, .925), (0, .92), (1.28, .90), (2.10, .815)], plan=[(-2.12, -.04), (0, 0), (2.10, -.05)], dudak=(.045, .014, B),
    burun=dict(bow=.10, p=3, prof=[(.15, -.03), (.26, .02), (.44, .02), (.52, 0), (.74, .01), (.81, -.01)]), kuyruk=dict(bow=.05, prof=[(.26, -.03), (.42, .02), (.54, .02), (.60, 0), (.90, -.01)]),
    kabin=dict(z0=.76, t0=.30, t1=-.72, z1=-1.16, y=1.315, tw=.60, tac=.035, tepe_z=-.2, rad=(.05, .35, .08), cam=[(-.92, -.42, .06, 0), (-.34, .04)], bow=.09, bowr=.06, ar_f=.90), koltuk=(.42, -.06, .34)),
    dict(far=("kare", -.095, .50, .90, .12, 0), izg=("yatay", -.16, -.03, .44, .44, 5), ag=("yatay", .04, .14, .56, .56, 3), stop=("blok", -.13, .40, .90, .13), en=(-.13, .36), pl=-.35, egz=("sol", .52), kan=("ordek", .05))),
"rod": (dict(W=.965, zf=1.30, zr=-1.28, zon=2.06, zar=-2.10, sis_ar=.040, omuz=[(-2.1, .84), (-1.28, .90), (-.5, .83), (.5, .80), (1.3, .80), (1.8, .69), (2.06, .60)], orta=[(-2.1, .87), (-1.28, .93), (-.6, .88), (.8, .845), (1.4, .77), (2.06, .605)], burun=dict(bow=.27, prof=[(.15, -.04), (.26, 0), (.42, 0), (.54, -.03), (.62, -.08)]),
    kabin=dict(z0=.78, t0=.26, t1=-.30, z1=-1.02, y=1.165, tw=.60, tepe_z=-.05, rad=(.04, .1, .1), cam=[(-.30, .06)], bow=.17, bowr=.08, acik=True), koltuk=(.34, -.10, .34)),
    dict(far=("ince", -.055, .48, .88, .09, .03), izg=("petek", -.17, -.07, .32, .40, 10), ag=("yatay", .03, .14, .58, .50, 3), stop=("cift", -.10, .46, .90, .085), en=(-.10, .44), pl=-.32, egz=("cift", .50), kan=("kapak", {}), boynuz=True)),
"buggy": (dict(W=.985, r=.42, tw=.31, kemer=.075, zf=1.30, zr=-1.27, zon=1.94, zar=-1.94, omuz_ic=.20, ice=.12, kiris=.80, alt=[(-1.86, .52), (-1.5, .36), (1.5, .36), (1.86, .50)], omuz=[(-1.86, .92), (-1.24, .985), (-.5, .80), (.5, .78), (1.28, .955), (1.86, .82)], orta=[(-1.86, .90), (-1.0, .92), (0, .86), (.8, .86), (1.28, .84), (1.86, .74)], plan=[(-1.86, -.05), (-.6, -.10), (.5, -.10), (1.28, 0), (1.86, -.07)],
    burun=dict(bow=.20, p=2.2, prof=[(.45, -.08), (.58, 0), (.72, 0), (.82, -.05)]), kuyruk=dict(bow=.10, prof=[(.48, -.06), (.6, 0), (.8, 0), (.92, -.03)]), dudak=(.030, .016, KRB), taban_y=.46,
    kabin=dict(z0=.62, t0=.36, t1=-.30, z1=-.92, y=1.33, tw=.56, gen=.70, tepe_z=-.05, rad=(.02, .1, .1), cam=[(-.30, .06)], bow=.06, bowr=.02, acik=True), koltuk=(.56, -.12, .32)),
    dict(far=("yuvarlak", .02, .42, .62, .18, 0), izg=None, ag=None, stop=("yuvarlak", -.12, .50, .82, .10), en=(-.12, .46), pl=None, egz=("cift", .30), kan=("kapak", dict(w=.60, c=.18)), kaput=False, dif=False, dudak_=False, kapi=0, ayna=.02, silecek=False)),
"ev": (dict(W=.965, zon=2.12, zar=-2.18, zf=1.40, zr=-1.38, r=.36, omuz=[(-2.18, .90), (-1.4, .925), (0, .86), (1.4, .815), (1.85, .72), (2.12, .62)], orta=[(-2.18, .93), (-1.4, .95), (0, .93), (1.0, .89), (1.6, .79), (2.12, .635)], burun=dict(bow=.27, p=2.4, prof=[(.15, -.03), (.26, .01), (.42, .0), (.54, -.03), (.64, -.09)]), kuyruk=dict(bow=.15, prof=[(.26, -.09), (.42, 0), (.62, 0), (.80, -.01), (.94, .0)]),
    kabin=dict(z0=1.10, t0=.26, t1=-.62, z1=-1.80, y=1.285, tw=.565, tepe_z=-.16, rad=(.2, .8, .5), cam=[(-1.22, -.42, .10, .02), (-.35, .06)], bow=.20, bowr=.12, ar_f=.84), koltuk=(.40, .02, .34)),
    dict(far=("cizgi", -.05, .34, .90, .05, .02), izg=None, ag=("yatay", .03, .12, .62, .56, 2), stop=("ince", -.10, .40, .92, .06), en=(-.10, .39), pl=-.36, egz=("cift", .50), kan=("kapak", dict(w=.74)), kapi=2)),
}
TIP["dag_coupe"] = (birles(TIP["coupe"][0], dict(W=.975, r=.41, tw=.29, kemer=.075, zon=2.10, zar=-2.06, alt=[(-2.06, .52), (-1.6, .38), (1.6, .38), (2.1, .50)], omuz=[(-2.06, 1.04), (-1.33, 1.08), (-.5, 1.03), (.5, 1.0), (1.33, 1.0), (1.8, .92), (2.1, .82)], orta=[(-2.06, 1.07), (-1.4, 1.11), (0, 1.09), (.8, 1.07), (1.5, 1.0), (2.1, .83)], burun=dict(bow=.22, prof=[(.40, -.10), (.52, 0), (.66, 0), (.76, -.03), (.84, -.08)]), kuyruk=dict(bow=.12, prof=[(.42, -.09), (.55, 0), (.74, 0), (.9, -.03), (1.06, -.05)]), dudak=(.060, .020, KRB), taban_y=.48,
    kabin=dict(z0=.90, t0=.24, t1=-.72, z1=-1.50, y=1.455, tw=.59), koltuk=(.54, -.08, .34))), birles(TIP["coupe"][1], dict(ag=("petek", .02, .13, .52, .46, 12), dif=False, dudak_=False, pl=-.36)))
TIP["fren_shooting"] = (birles(TIP["coupe"][0], dict(kabin=dict(z0=.86, t0=.12, t1=-1.42, z1=-1.98, y=1.255, yt=1.20, tw=.575, tepe_z=-.35, rad=(.10, .9, .14), cam=[(-1.62, -.60, .20, .02), (-.53, .06)], bowr=.08, ar_f=.88), zar=-2.14, omuz=[(-2.14, .89), (-1.5, .91), (-.6, .865), (.5, .83), (1.33, .80), (1.9, .70), (2.2, .64)], orta=[(-2.14, .915), (-1.5, .94), (0, .92), (.8, .89), (1.5, .80), (2.0, .70), (2.2, .65)])), birles(TIP["coupe"][1], dict(kan=("cati", {}), bagaj=False)))

GT = dict(sis_on=.030, sis_ar=.055, dudak=(.030, .012, B), W=.965)       # genişletilmiş yarış gövdesi
RALLI = dict(sis_on=.030, sis_ar=.040, dudak=(.040, .016, B), kemer=.060)

def yap_oto(k, tip, g=None, o=None, b2="#16181C", b3=W_, desen=-1, jant=("kol", GRI, None, 5), kask=W_, tulum="#1E2128", ek=(), cat=None, mal=KIZ, dis="yol", kapi_kol=None, **bil):
    G, O = TIP[tip]; O = birles({"kapi": 1, "kaput": True, "bagaj": True, "dif": True, "dudak_": True, "silecek": True, "ayna": 0., "krom": SIYAH}, O); O.update(o or {}); m = yeni(k, b2, b3, desen, **bil); s = Sac(m, **birles(G, g or {})); m.S = None; s.S = dict(zf=s.zf, zr=s.zr, r=s.r, tw=s.tw, tx=s.tx)
    if O.get("govde2"): s.boya = O["govde2"]
    s.govde(); s.kabin(cat, krom=O["krom"], orta_cam=O.get("orta_cam")); yo, ya = s.omuzf(s.zon), s.omuzf(s.zar); bo, ba = s.altf(s.zon), s.altf(s.zar); s.yo, s.ya, s.bo, s.ba = yo, ya, bo, ba
    if O["kapi"]: kapilar(s, O["kapi"], boy=O.get("kapy", 1.16) if O["kapi"] == 1 else 1.16, kol=kapi_kol or (KROM if O["krom"] == KROM else SIYAH))
    if O["kaput"]: kaput(s, bagaj=O["bagaj"])
    if O["silecek"]: silecek(s)
    aynalar(s, col=O.get("ayna_renk", B if O["krom"] != KROM else KROM))
    f = O["far"]
    if f[0] == "ust": farlar_ust(s, "", *f[1:])
    elif f[0] == "yuv_ust": yuvarlak_ust(s, *f[1:])
    elif f: far(s, f[0], yo+f[1], *f[2:])
    q = O["izg"]; dort = lambda a, b, w0, w1: [(-w0, a), (w0, a), (w1, b), (-w1, b)]; cc = KROM if O["krom"] == KROM else KRB
    if q: agiz(s, dort(yo+q[1], yo+q[2], q[3], q[4]), q[0], q[5], cc, cc if O["krom"] == KROM else KRB)
    q = O["ag"]
    if q: agiz(s, dort(bo+q[1], bo+q[2], q[3], q[4]), q[0], q[5])
    if O.get("yag"): x0, x1, a, b = O["yag"]; agiz(s, [(x0, bo+a), (x1, bo+a+.02), (x1-.02, bo+b), (x0+.04, bo+b-.02)], "yatay", 2, ayna=True)
    if O["dudak_"]: dudak(s, .03 if O["dudak_"] is True else O["dudak_"], kanatcik=O.get("ucgen", False))
    if O.get("tampon"): tampon(s, True, y=bo+.105); tampon(s, False, y=ba+.17)
    q = O["stop"]; stop(s, q[0], ya+q[1], *q[2:]); enerji(s, ya+O["en"][0], O["en"][1])
    if O["pl"] is not None: plaka(s, ya+O["pl"])
    if O["dif"]: difuzor(s, isik=O.get("yagmur", False))
    q = O["egz"]; uclar(s, q[0], q[1], ba+q[2] if len(q) > 2 else None, O.get("egz_r", .046)); rozet(s, s.on, 0, yo-(.03 if not O["izg"] else .028)+O.get("roz", 0)); rozet(s, s.arka, 0, ya-.045 if abs(O["en"][0]) > .085 else ya+O["en"][0]-.075, .028)
    if O.get("agz"): yan_agiz(s)
    if O.get("mk"): motor_kapagi(s, *O["mk"])
    if O.get("boynuz"): boynuz(s)
    if s.kasa: yama(m, s.arka, [(-.70, ya-.27), (.70, ya-.27), (.70, ya-.03), (-.70, ya-.03)], SIYAH, .0025, 4, 1, ayna=False) if False else hat(m, s.arka, [(.80, ya-.02), (.80, ba+.12), (0, ba+.12)])
    s.O = O; [e_(s) for e_ in ek]; kn, kp = O["kan"]
    if kn == "ordek": ordek(s, kp) if not isinstance(kp, dict) else ordek(s, **kp)
    if kn == "kapak": s.kapakcik(**kp)
    if kn == "cati": cati_kanat(s, **kp)
    if kn == "gt": gt_kanat(s, **kp)
    ky, kz, kx = s.koltuk
    with m.at(kx, 0, 0): surucu(m, dict(koltuk=(ky, kz)), kask, bil.get("kask2", m.bilgi["boya"]), tulum)
    m.bilgi["kokpit"] = [ky, kz, kx]; st, jr, jd, jn = jant; teker(m, s.S, st, jr, jd, jn, dis, mal); return m
def yuvarlak_ust(s, z, x, h=.20):
    """Çamurluğun ucunda yatık yuvarlak far (arkadan motorlu spor araba)."""
    m = s.m; p = s.ust(x, z); n = norm(s.ust, x, z); n = dis_(p, n); n = n*np.array([.3, .55, 0])+np.array([0, 0, .62]); n /= np.linalg.norm(n); u = np.cross((0, 1., 0), n); u /= np.linalg.norm(u); v = np.cross(n, u); R_ = h/2; P = lambda q, a, t: tuple(p+n*t+(u*math.cos(a)*.92+v*math.sin(a)*1.10)*q); A = np.linspace(0, 2*math.pi, 21)
    def g(m):
        m.yuzey([[P(R_*1.14, a, -.12), P(R_*1.12, a, .012), P(R_*1.0, a, .020), P(R_*.94, a, .008)] for a in A], lambda i, j: [B, KROM, SIYAH][j], ters=False); m.yelpaze([P(R_*.95, a, .009) for a in A[:-1]], r("#39414A", METAL))
        with m.part("lamp_head"): m.yuzey([[P(R_*.84, a, .012), P(R_*.62, a, .018)] for a in A], FAR, ters=False); m.yelpaze([P(R_*.38, a, .018) for a in A[:-1]], FAR)
    iki(m, g)

def yap(k):
    m = BUL[k](); m.key = k; m.title = AD[k]; m.bitir(); return m
def liste(A):
    out = []
    for a in A: out += [k for k in BUL if DUN[k] == a] if a in set(DUN.values()) else [a]
    return out
def yeni(k, b2="#16181C", b3=W_, desen=0, p=None, **q):
    m = Oto(k, k); p = p or RENK.get(k, "#C02020"); m.boya = {B: r(p, BOYA), B2: r(b2, DUZ), B3: r(b3, DUZ)}; m.bilgi |= dict(boya=p, b2=b2, b3=b3, desen=desen, **q); return m
from araba85 import DUNYA
RENK, AD = {}, {}
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "arabalar.txt"), encoding="utf8"):
    if l.strip(): k_, p_, a_ = l.rstrip("\n").split("|"); RENK[k_], AD[k_] = p_, a_
class _Kur:
    """k arabasını tablodaki satırından kurar."""
    def __init__(s, k, satir): s.k, s.q = k, satir
    def __call__(s): return yap_oto(s.k, **s.q)
BUL = {k: _Kur(k, q) for L in DUNYA.values() for k, q in L.items()}; DUN = {k: d for d, L in DUNYA.items() for k in L}
