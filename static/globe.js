(function(){
  var cv=document.getElementById('globe'),ctx=cv.getContext('2d');
  var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
  var W,H,dpr,R;
  function size(){var r=cv.getBoundingClientRect();dpr=Math.min(window.devicePixelRatio||1,2);W=r.width;H=r.height;cv.width=W*dpr;cv.height=H*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);R=Math.min(W,H)*.40}
  size();addEventListener('resize',function(){size();if(reduce)draw()});

  var N=170,pts=[],i,j,ga=Math.PI*(3-Math.sqrt(5));
  for(i=0;i<N;i++){var y=1-2*i/(N-1),r=Math.sqrt(1-y*y),t=i*ga;pts.push({x:Math.cos(t)*r,y:y,z:Math.sin(t)*r,k:(i%11===0)})}
  var edges=[];
  for(i=0;i<N;i++)for(j=i+1;j<N;j++){var dx=pts[i].x-pts[j].x,dy=pts[i].y-pts[j].y,dz=pts[i].z-pts[j].z;if(dx*dx+dy*dy+dz*dz<.17)edges.push([i,j])}
  var names={0:'8085',22:'Digital',44:'VLSI',66:'8051',88:'Signals',110:'Analog',132:'Comm',154:'Embedded'};
  Object.keys(names).forEach(function(k){pts[k].label=names[k];pts[k].k=true});

  var rot=0.6,tiltX=.28,tx=.28,ty=0,vy=0,drag=false,lx=0,ly=0,running=true,t0=0;
  var stage=cv.parentNode;
  stage.addEventListener('pointerdown',function(e){drag=true;lx=e.clientX;ly=e.clientY;stage.setPointerCapture(e.pointerId)});
  stage.addEventListener('pointerup',function(){drag=false});
  stage.addEventListener('pointermove',function(e){
    if(drag){vy=(e.clientX-lx)*.0016;rot+=vy;tx=Math.max(-.7,Math.min(.9,tx+(e.clientY-ly)*.003));lx=e.clientX;ly=e.clientY}
    else if(e.pointerType==='mouse'){var r=stage.getBoundingClientRect();ty=((e.clientX-r.left)/r.width-.5)*.35;tx=.28+((e.clientY-r.top)/r.height-.5)*.35}
  });
  stage.style.touchAction='pan-y';

  function draw(){
    ctx.clearRect(0,0,W,H);
    var cx=W/2,cy=H/2,cr=Math.cos(rot+ty),sr=Math.sin(rot+ty),cxr=Math.cos(tiltX),sxr=Math.sin(tiltX),P=[],p,q;
    for(i=0;i<N;i++){
      p=pts[i];
      var x1=p.x*cr+p.z*sr,z1=-p.x*sr+p.z*cr;
      var y2=p.y*cxr-z1*sxr,z2=p.y*sxr+z1*cxr;
      var s=1/(1-z2*.28);
      P.push({x:cx+x1*R*s,y:cy+y2*R*s,z:z2,s:s});
    }
    /* edges */
    ctx.lineWidth=1;
    for(i=0;i<edges.length;i++){
      var a=P[edges[i][0]],b=P[edges[i][1]],d=(a.z+b.z)/2,al=.05+.30*(d+1)/2;
      ctx.strokeStyle='rgba(28,78,117,'+(al*1.5).toFixed(3)+')';
      ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
    }
    /* nodes, back to front */
    var order=P.map(function(_,k){return k}).sort(function(m,n){return P[m].z-P[n].z});
    for(var k=0;k<order.length;k++){
      var id=order[k],o=P[id],pt=pts[id],dep=(o.z+1)/2;
      var rad=(pt.k?2.6:1.5)*o.s*(.7+dep*.8);
      ctx.beginPath();ctx.arc(o.x,o.y,rad,0,6.283);
      ctx.fillStyle=pt.k?'rgba(28,120,170,'+(.5+dep*.5)+')':'rgba(47,160,198,'+(.3+dep*.6)+')';
      ctx.fill();
      if(pt.k){ctx.beginPath();ctx.arc(o.x,o.y,rad*2.6,0,6.283);ctx.fillStyle='rgba(47,160,198,'+(.06+dep*.12)+')';ctx.fill()}
      if(pt.label&&o.z>.05){
        ctx.font='500 12px Inter,system-ui,sans-serif';ctx.fillStyle='rgba(6,24,38,'+Math.min(1,(o.z+.1)*1.3)+')';
        ctx.fillText(pt.label,o.x+9,o.y+4);
      }
    }
  }
  function loop(ts){
    if(!running)return;
    if(!drag){vy*=.94;rot+=.0024+vy}
    tiltX+=(tx-tiltX)*.06;
    draw();requestAnimationFrame(loop);
  }
  if(reduce){draw()}else{requestAnimationFrame(loop)}
  if('IntersectionObserver' in window&&!reduce){
    new IntersectionObserver(function(es){var v=es[0].isIntersecting;if(v&&!running){running=true;requestAnimationFrame(loop)}else if(!v){running=false}}).observe(cv);
  }
  document.addEventListener('visibilitychange',function(){if(document.hidden)running=false;else if(!reduce&&!running){running=true;requestAnimationFrame(loop)}});
})();
