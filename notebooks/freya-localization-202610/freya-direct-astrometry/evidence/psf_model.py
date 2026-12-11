import numpy as np
from scipy.ndimage import map_coordinates,spline_filter
from scipy.optimize import least_squares
class PSFFitter:
 def __init__(self,psf,scale):
  cy,cx=np.unravel_index(np.argmax(psf),psf.shape);radius=int(round(240/scale));p=psf[cy-radius:cy+radius+1,cx-radius:cx+radius+1].copy();p/=p[radius,radius]
  self.coef=spline_filter(p,order=3);self.center=radius;self.scale=scale;self.half=int(round(80/scale));self.gy,self.gx=np.mgrid[-self.half:self.half+1,-self.half:self.half+1];self.radius=60/scale;self.mask=self.gx**2+self.gy**2<=self.radius**2;self.bound=16/scale
 def template(self,dx,dy,x,y):return map_coordinates(self.coef,[self.center+y-dy,self.center+x-dx],order=3,prefilter=False,mode='constant')
 def fit(self,data,fx=0.,fy=0.):
  x=(self.gx-fx)[self.mask];y=(self.gy-fy)[self.mask];d=data[self.mask];background=np.median(d);near=(abs(x)<self.bound)&(abs(y)<self.bound);norm=max(np.max(d[near])-background,1e-12);k=np.argmax(np.where(near,d,-np.inf));initial=[float(x[k]),float(y[k]),1,background/norm,0,0]
  def model(p):return p[2]*self.template(p[0],p[1],x,y)+p[3]+p[4]*x/self.radius+p[5]*y/self.radius
  r=least_squares(lambda p:model(p)-d/norm,initial,bounds=([-self.bound,-self.bound,0,-np.inf,-np.inf,-np.inf],[self.bound,self.bound,np.inf,np.inf,np.inf,np.inf]),xtol=1e-10,ftol=1e-10,gtol=1e-10,max_nfev=150);p=r.x;residual=(d/norm-model(p))*norm
  return {'dx':float(p[0]),'dy':float(p[1]),'amplitude':float(p[2]*norm),'success':bool(r.success),'boundary':bool(max(abs(p[:2]))>self.bound-.05),'residual_fraction':float(np.sqrt(np.mean(residual**2))/(p[2]*norm))}
 def cut(self,image,px,py):
  ix=int(round(float(px)));iy=int(round(float(py)));h=self.half;return image[iy-h:iy+h+1,ix-h:ix+h+1].copy(),ix,iy
