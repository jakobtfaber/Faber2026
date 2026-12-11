from casatools import measures
m=measures(); utc=m.epoch('UTC','2023/03/25/01:43:14');tai=m.measure(utc,'TAI')
delta=(tai['m0']['value']-utc['m0']['value'])*86400
print('CASA TAI minus UTC at observation [seconds]:',delta)
assert abs(delta-37)<1e-5
