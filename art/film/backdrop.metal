// What is behind the app's window: dots in rings round one point. The window is already drawn; this leaves it alone and rounds its corners.
// Lengths are in the pixels of a clip, 1728 across.
inline float bd_round(float2 p,float2 c,float2 h,float r) { float2 q=abs(p-c)-h+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
kernel void muoi_backdrop(device uchar4 *img [[buffer(0)]],constant BmCustomUni &u [[buffer(1)]],uint2 g [[thread_position_in_grid]]) {
    uint2 at=uint2(u.x0+g.x,u.y0+g.y); uint i=at.y*u.stride+at.x; float px=1728./u.w; float2 p=(float2(at)+.5)*px;
    float2 middle=float2(u.params[0],u.params[1]), corner=float2(u.params[2],u.params[3]), h=float2(u.params[4],u.params[5])*.5;
    float radius=u.params[6], up=u.params[7], foot=u.params[8], dark=u.params[9]; // radius 0: only the shadow of a window that has its own corners
    float2 d=p-middle; float r=length(d), dots=0.;
    for (int k=-1;k<=1;k++) {
        float R=14.*(round(r/14.)+k); if (R<14.) continue;
        float n=round(6.2832*R/14.), a=(atan2(d.y,d.x)-R)*n/6.2832, b=round(a)/n*6.2832+R, size=1.2+1.3*max(0.,sin(R/95.));
        dots=max(dots,clamp((size-length(p-middle-R*float2(cos(b),sin(b))))/px+.5,0.,1.));
    }
    float3 c=mix(float3(7./255.),float3(242,239,232)/255.,.20*dots);
    if (up>0.) {
        float e=bd_round(p,corner+h,h,max(radius,30.)); c*=1.-up*.95*exp(-pow(max(e,0.)/34.,2.));
        if (radius>0.) { c=mix(c,float3(img[i].zyx)/255.,up*clamp(.5-e/px,0.,1.)); c=mix(c,float3(58,58,62)/255.,up*clamp((1.5-abs(e))/px+.5,0.,1.)); }
    }
    if (dark>0.) c=mix(c,float3(7./255.),dark*clamp((p.y-foot)/(1080.-foot),0.,1.));
    img[i]=uchar4(uchar3(clamp(c.zyx,0.,1.)*255.+.5),255);
}
