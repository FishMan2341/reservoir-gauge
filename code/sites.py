# lon, lat (public coordinates), half-width of the image window in metres, meter units, capacity (None = clip-elbow rule)
SITES={'dino':(-4.0696,53.1373,1000),'crua':(-5.1112,56.4112,1000),'ffes':(-3.9905,52.9810,1000)}
HALF={'dino':800,'crua':1000,'ffes':800}
UNITS={'dino':[f'T_DINO-{i}' for i in range(1,7)],'crua':[f'T_CRUA-{i}' for i in range(1,5)],'ffes':[f'T_FFES-{i}' for i in range(1,5)]}
def sealed(site,end): return not(site=='dino' and end<='2020-12-31')
