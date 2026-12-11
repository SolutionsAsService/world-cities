import itertools, math
def lin(c): c/=255; return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def rgb(h): h=h.lstrip('#'); return [int(h[i:i+2],16) for i in (0,2,4)]
def lum(h): r,g,b=map(lin,rgb(h)); return .2126*r+.7152*g+.0722*b
def cr(a,b): x,y=sorted((lum(a),lum(b)),reverse=True); return (x+.05)/(y+.05)
def lab(h):
    r,g,b=map(lin,rgb(h))
    X=(.4124*r+.3576*g+.1805*b)/.95047; Y=.2126*r+.7152*g+.0722*b; Z=(.0193*r+.1192*g+.9505*b)/1.08883
    f=lambda t:t**(1/3) if t>.008856 else 7.787*t+16/116
    return 116*f(Y)-16,500*(f(X)-f(Y)),200*(f(Y)-f(Z))
def de(a,b): return math.dist(lab(a),lab(b))
# Source: city-lamp spectra seen from orbit (night-side imagery): HPS sodium, LPS sodium, mercury, metal halide, LED, fluorescent.
NIGHT="#0a0e1a"; PAPER="#f4efe3"
LIGHT={"Asia":"#ffb02e","Europe":"#3f93ff","Africa":"#ff5a3c","North America":"#38d9a9","South America":"#f06bd0","Oceania":"#c9b6ff"}
INK  ={"Asia":"#8a5300","Europe":"#1f5fae","Africa":"#b8321a","North America":"#0b7a5c","South America":"#a8268a","Oceania":"#5b3fb8"}
SIGNAL="#fff7d6"
if __name__=="__main__":
    for nm,pal,bg,need in (("night",LIGHT,NIGHT,3),("paper",INK,PAPER,4.5)):
        print(nm,"min dE",round(min(de(a,b) for a,b in itertools.combinations(pal.values(),2)),1))
        for k,v in pal.items(): print(" ",k,v,"contrast",round(cr(v,bg),2),"ok" if cr(v,bg)>=need else "LOW")
    print("signal on night",round(cr(SIGNAL,NIGHT),2))
