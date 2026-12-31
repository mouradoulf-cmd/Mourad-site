(function(){'use strict';
var $=function(s,r){return(r||document).querySelector(s)},$$=function(s,r){return[].slice.call((r||document).querySelectorAll(s))},H=document.documentElement;
var RM=matchMedia('(prefers-reduced-motion:reduce)').matches,small=innerWidth<=900;
var cl=function(v,a,b){return Math.min(b,Math.max(a,v))},ss=function(a,b,x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
/* ---------- révélations ---------- */
if('IntersectionObserver'in window&&!RM){H.classList.add('ok');var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px',threshold:.05});$$('.rv').forEach(function(e){io.observe(e)})}
/* ---------- WebGL : l'ouverture en mille trous ---------- */
var VS='attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
var LIB='precision highp float;varying vec2 v;uniform vec2 R;uniform float M,T;uniform vec3 P[10];'+
'vec2 h2(vec2 p){p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)));return fract(sin(p)*43758.5453);}'+
'float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i).x,h2(i+vec2(1,0)).x,f.x),mix(h2(i+vec2(0,1)).x,h2(i+1.).x,f.x),f.y);}'+
'float fb(vec2 p){return n(p)*.5+n(p*2.1+7.)*.3+n(p*4.7+3.)*.2;}'+
/* distance signée à l'ensemble des trous : <0 = dedans */
'float holes(vec2 q,float m,float rest){vec2 i=floor(q),f=fract(q);float d=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),o=h2(i+g);float k=h2(i+g+31.).x;float r=min(rest*(.35+k*k*1.1)+smoothstep(k*.6,k*.6+.4,m),1.08);d=min(d,length(g+.14+o*.72-f)-r);}return d-smoothstep(.8,1.,m)*.6;}'+
'float ptr(vec2 u){float s=0.;for(int i=0;i<10;i++){vec2 d=(u-P[i].xy);s+=P[i].z*exp(-dot(d,d)*34.);}return min(s,1.);}';
var FS_PLATE=LIB+'uniform sampler2D A,B;uniform float ra,rb;vec4 tx(sampler2D s,float a){vec2 c=v-.5;c=mat2(cos(a),-sin(a),sin(a),cos(a))*c;c+=.5;c.y=1.-c.y;if(c.x<0.||c.y<0.||c.x>1.||c.y>1.)return vec4(0.);return texture2D(s,c);}'+
'void main(){float m=min(M+ptr(v)*.52,1.);float d=holes(v*8.5,m,0.)-0.03;if(m<.001)d=1.;vec4 a=tx(A,ra),b=tx(B,rb);float w=.012*8.5/ (R.x/400.);float o=smoothstep(w,-w,d);'+
'float rim=smoothstep(.17,.0,d)*step(0.,d)*step(.001,m)*(1.-smoothstep(.85,1.,m));a.rgb=mix(a.rgb,a.rgb*vec3(1.25,.86,.5),rim*.75*a.a);float sh=smoothstep(-.34,0.,d)*o*(1.-smoothstep(.75,1.,m));b.rgb*=1.-sh*.62;gl_FragColor=mix(a,b,o);}';
var FS_MILLE=LIB+'uniform sampler2D A;uniform float ar;'+
'float hh(vec2 u,float m){return min(min(holes(u*6.,m,.1),holes(u*13.+5.,m*.9,.17)),holes(u*27.+11.,m*.7,.2)*.7);}'+
'float ht(vec2 u,float m){float d=min(min(holes(u*6.,m,.1)*.17,holes(u*13.+5.,m*.9,.17)*.077),holes(u*27.+11.,m*.7,.2)*.037);return smoothstep(-.02,.005,d);}'+
'void main(){vec2 u=vec2(v.x*R.x/R.y,v.y);float m=min(M+ptr(u)*.6,1.);float e=1.6/R.y;float h=ht(u,m),hx=ht(u+vec2(e,0.),m),hy=ht(u+vec2(0.,e),m);'+
'vec2 g=vec2(h-hx,h-hy)/e*.011;vec3 N=normalize(vec3(g,1.));vec3 L=normalize(vec3(-.55,.65,.75));float li=dot(N,L);'+
'float f=fb(u*3.2),f2=fb(u*46.);vec3 c=mix(vec3(.965,.79,.47),vec3(.87,.58,.25),smoothstep(.35,.75,f));c=mix(c,vec3(.72,.40,.15),smoothstep(.62,.95,f)*.55);c*=.93+f2*.14;'+
'c*=.42+li*.86;c+=pow(max(dot(reflect(-L,N),vec3(0.,0.,1.)),0.),22.)*.16;'+
'float d=hh(u,m);float big=min(holes(u*6.,m,.1),holes(u*13.+5.,m*.9,.17));float op=smoothstep(.0,-.05,big-.0)*smoothstep(.02,.3,m);float pit=smoothstep(.06,-.12,d);c=mix(c,c*vec3(.63,.45,.3),pit*(1.-op));'+
'vec2 t=v-.5;float s=R.x/R.y;if(s>ar)t.y*=ar/s;else t.x*=s/ar;t=t*(1.06-.06*M)+.5;t.y=1.-t.y;vec3 im=texture2D(A,t).rgb;im*=1.-smoothstep(-.4,0.,big)*(1.-smoothstep(.7,1.,m))*.66;'+
'im*=mix(.55,1.,smoothstep(-.1,.75,v.y+v.x*.25));gl_FragColor=vec4(mix(c,im,op),1.);}';
function Gl(cv,fs,urls,dprMax){var g=cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false});if(!g)return null;
 function sh(t,s){var o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(o));return o}
 var pr=g.createProgram();g.attachShader(pr,sh(g.VERTEX_SHADER,VS));g.attachShader(pr,sh(g.FRAGMENT_SHADER,fs));g.linkProgram(pr);if(!g.getProgramParameter(pr,g.LINK_STATUS))throw Error('link');g.useProgram(pr);
 g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);var a=g.getAttribLocation(pr,'p');g.enableVertexAttribArray(a);g.vertexAttribPointer(a,2,g.FLOAT,false,0,0);
 g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);var U={},o={g:g,tex:[],n:0,dead:false,u:function(k){return k in U?U[k]:(U[k]=g.getUniformLocation(pr,k))}};
 urls.forEach(function(s,i){var im=new Image;im.onload=function(){var t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);[[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]].forEach(function(x){g.texParameteri(g.TEXTURE_2D,x[0],x[1])});o.tex[i]=t;o.ar=im.width/im.height;if(++o.n===urls.length){o.ready=true;kick()}};im.src=s});
 o.size=function(){var d=Math.min(devicePixelRatio||1,dprMax),w=Math.round(cv.clientWidth*d),h=Math.round(cv.clientHeight*d);if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}g.viewport(0,0,w,h);g.uniform2f(o.u('R'),w,h)};
 o.trail=[];for(var i=0;i<10;i++)o.trail.push([0,0,0]);o.ti=0;o.lx=-9;o.ly=-9;
 o.touch=function(x,y){var dx=x-o.lx,dy=y-o.ly;if(dx*dx+dy*dy<.0022)return;o.lx=x;o.ly=y;o.trail[o.ti=(o.ti+1)%10]=[x,y,1];kick()};
 o.decay=function(){var on=false;o.trail.forEach(function(t){t[2]*=.965;if(t[2]<.012)t[2]=0;else on=true});return on};
 o.pts=function(){g.uniform3fv(o.u('P'),new Float32Array([].concat.apply([],o.trail)))};
 cv.addEventListener('webglcontextlost',function(e){e.preventDefault();o.dead=true;cv.style.display='none'});return o}
/* ---------- éléments ---------- */
var hero=$('.hero'),stage=$('.stage'),sun=$('.hero .sun svg'),acts=$$('.act'),dots=$$('.dots i'),cv=$('#cv'),p0=$('.p0'),mille=$('.mille'),mv=$('#mv'),m1=$('.m1'),m2=$('.m2'),deco=$('#deco'),fin=$('.fin'),fp=$('#fp'),fs=$('.fin .sun svg'),top_=$('.top'),bar=$('.bar'),scr=$('#scrub'),shade=$('.shade');
var hg=null,mg=null,x=small?'-s':'';
if(!RM){try{hg=Gl(cv,FS_PLATE,['houmous','terre','citron'].map(function(n){return'assets/img/plat-'+n+x+'.webp'}),small?1.6:1.5)}catch(e){hg=null}
 if('IntersectionObserver'in window){var mo=new IntersectionObserver(function(e){if(e[0].isIntersecting){mo.disconnect();try{mg=Gl(mv,FS_MILLE,['assets/img/houmous'+x+'.webp'],small?1.25:1)}catch(e2){mg=null}if(!mg)mv.style.display='none'}},{rootMargin:'120% 0px'});mo.observe(mille)}}
/* mots du texte de la maison */
var ws=[];if(!RM){var tx=scr.textContent;scr.setAttribute('aria-label',tx);scr.textContent='';tx.split(/ /).forEach(function(w){var s=document.createElement('span');s.setAttribute('aria-hidden','true');s.textContent=w;scr.appendChild(s);scr.appendChild(document.createTextNode(' '));ws.push(s)})}
var BG=[[184,31,69],[20,62,82],[186,88,10]],raf=0,cur={h:0,m:0},ly=0;
function prog(el){var r=el.getBoundingClientRect();return cl(-r.top/(r.height-innerHeight),0,1)}
function vis(el){var r=el.getBoundingClientRect();return r.bottom>-50&&r.top<innerHeight+50}
function kick(){if(!raf)raf=requestAnimationFrame(frame)}
function frame(){raf=0;var more=false,y=scrollY;
 top_.classList.toggle('solid',hero.getBoundingClientRect().bottom<90);top_.classList.toggle('away',y>innerHeight*2.4&&y>ly+2||(y>innerHeight*2.4&&y===ly&&top_.classList.contains('away')));ly=y;
 var rf=$('#reserver').getBoundingClientRect();bar.classList.toggle('up',y>innerHeight*.7&&!(rf.top<innerHeight*.6&&rf.bottom>innerHeight*.5));
 if(RM)return;
 if(vis(hero)){var t=prog(hero),d=t-cur.h;cur.h+=d*(small?.28:.12);if(Math.abs(d)>.0004)more=true;else cur.h=t;var p=cur.h;
  var a=ss(.2,.46,p),b=ss(.6,.86,p),k=a<1?0:1,m=k?b:a,c0=BG[k],c1=BG[k+1];
  stage.style.setProperty('--bg','rgb('+c0.map(function(v,i){return Math.round(v+(c1[i]-v)*m)}).join()+')');
  sun.style.transform='rotate('+(p*150)+'deg)';
  var o=[1-ss(.17,.27,p),ss(.36,.46,p)*(1-ss(.57,.66,p)),ss(.76,.87,p)],yy=[-ss(.15,.29,p)*90,(1-ss(.34,.47,p))*70-ss(.56,.67,p)*70,(1-ss(.74,.88,p))*70];
  acts.forEach(function(e,i){e.style.opacity=o[i];e.style.transform='translateY('+yy[i]+'px)';e.style.visibility=o[i]>.01?'visible':'hidden'});
  dots.forEach(function(e,i){e.classList.toggle('on',i===(p<.33?0:p<.73?1:2))});
  if(hg&&hg.ready&&!hg.dead){var g=hg.g;hg.size();var dc=hg.decay();if(dc)more=true;hg.pts();g.uniform1f(hg.u('M'),m);
   g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,hg.tex[k]);g.uniform1i(hg.u('A'),0);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,hg.tex[k+1]);g.uniform1i(hg.u('B'),1);
   g.uniform1f(hg.u('ra'),-p*2.1);g.uniform1f(hg.u('rb'),-p*2.1);g.drawArrays(g.TRIANGLES,0,3);if(p0)p0.style.visibility='hidden'}
  else p0.style.transform='rotate('+p*60+'deg)'}
 if(vis(mille)){var t2=prog(mille),d2=t2-cur.m;cur.m+=d2*(small?.3:.13);if(Math.abs(d2)>.0004)more=true;else cur.m=t2;var q=cur.m,mm=ss(.14,.78,q)*1.02;
  m1.style.opacity=1-ss(.2,.42,q);m1.style.transform='translateY('+(-ss(.12,.45,q)*60)+'px)';m2.style.opacity=ss(.66,.84,q);shade.style.opacity=ss(.55,.84,q);m2.style.transform='translateY('+(1-ss(.68,.88,q))*50+'px)';
  if(mg&&mg.ready&&!mg.dead){var w=mg.g;mg.size();if(mg.decay())more=true;mg.pts();w.uniform1f(mg.u('M'),Math.min(mm,1));w.uniform1f(mg.u('ar'),mg.ar);w.activeTexture(w.TEXTURE0);w.bindTexture(w.TEXTURE_2D,mg.tex[0]);w.uniform1i(mg.u('A'),0);w.drawArrays(w.TRIANGLES,0,3)}}
 var r=deco.getBoundingClientRect();if(r.bottom>-900&&r.top<innerHeight+100)deco.style.transform='rotate('+(y*.045)+'deg)';
 if(vis(fin)){var fr=fin.getBoundingClientRect(),z=1-cl(fr.top/innerHeight,0,1);fp.style.transform='translateY('+(1-z)*140+'px) rotate('+(z*70-70)+'deg)';fs.style.transform='rotate('+(z*-60)+'deg)'}
 if(vis(scr)){var sr=scr.getBoundingClientRect(),sp=cl((innerHeight*.88-sr.top)/(innerHeight*.5+sr.height*.6),0,1)*(ws.length+4);ws.forEach(function(e,i){e.style.setProperty('--o',cl(.16+(sp-i)*.3,.16,1))})}
 if(more)kick()}
addEventListener('scroll',kick,{passive:true});addEventListener('resize',kick);
function bind(el,get,asp){function f(e){var o=get();if(!o)return;var r=(asp?mv:cv).getBoundingClientRect(),px=(e.clientX-r.left)/r.width,py=1-(e.clientY-r.top)/r.height;o.touch(asp?px*r.width/r.height:px,py)}el.addEventListener('pointermove',f,{passive:true});el.addEventListener('pointerdown',f,{passive:true});el.addEventListener('touchmove',function(e){var t=e.touches[0];f(t)},{passive:true})}
bind(stage,function(){return hg});bind($('.mstage'),function(){return mg},1);kick();
/* ---------- vins ---------- */
var tb=$$('.tabs button');function pick(b){tb.forEach(function(q){var on=q===b,k=q.id.slice(2);q.setAttribute('aria-selected',on);q.tabIndex=on?0:-1;$('#p-'+k).hidden=!on;$('.vimg [data-k='+k+']').classList.toggle('on',on)})}
tb.forEach(function(b,i){b.addEventListener('click',function(){pick(b)});b.addEventListener('keydown',function(e){var d=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(d){var n=tb[(i+d+tb.length)%tb.length];n.focus();pick(n)}})});
/* ---------- horaires (heure de Paris) ---------- */
var pz=new Date(new Date().toLocaleString('en-US',{timeZone:'Europe/Paris'})),dow=pz.getDay(),mn=pz.getHours()*60+pz.getMinutes();
function slots(d){return d===0?[]:d===6?[[1080,1320]]:[[540,900],[1080,d===5?1320:1290]]}
var fm=function(m){return Math.floor(m/60)+'h'+(m%60?('0'+m%60).slice(-2):'')},J=['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'];
(function(){var s=slots(dow),op=s.filter(function(x){return mn>=x[0]&&mn<x[1]})[0],e=$('#stat'),t;if(op)t='Ouvert, jusqu’à '+fm(op[1]);else{e.classList.add('c');var n=s.filter(function(x){return mn<x[0]})[0];if(n)t='Fermé, ouvre à '+fm(n[0]);else for(var i=1;i<8;i++){var z=slots((dow+i)%7);if(z.length){t='Fermé, ouvre '+(i===1?'demain':J[(dow+i)%7])+' à '+fm(z[0][0]);break}}}e.innerHTML='<i></i>';e.appendChild(document.createTextNode(t));e.hidden=false;var tr=$('tr[data-d="'+dow+'"]');if(tr)tr.classList.add('now')})();
/* ---------- réservation ---------- */
var S={d:null,h:null,n:2},days=$('#days'),hrs=$('#hrs');
for(var i=0,c=0;c<12;i++){var dt=new Date(pz.getFullYear(),pz.getMonth(),pz.getDate()+i),w=dt.getDay();if(w===0||(i===0&&mn>1230))continue;c++;(function(dt,i){var b=document.createElement('button');b.type='button';b.setAttribute('aria-pressed','false');b.innerHTML='<small>'+(i===0?'auj.':J[dt.getDay()].slice(0,3)+'.')+'</small><b>'+dt.getDate()+'</b><small>'+dt.toLocaleDateString('fr-FR',{month:'short'})+'</small>';b.setAttribute('aria-label',dt.toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long'}));b.onclick=function(){S.d=dt;S.today=i===0;S.h=null;press(days,b);times();up()};days.appendChild(b)})(dt,i)}
function press(p,b){$$('button',p).forEach(function(q){q.setAttribute('aria-pressed',q===b)})}
function times(){hrs.innerHTML='';var w=S.d?S.d.getDay():1,a=[];if(w!==6)a.push(['Midi',[720,750,780,810]]);a.push(['Soir',w>4?[1140,1170,1200,1230,1260]:[1140,1170,1200,1230]]);a.forEach(function(g){var l=g[1].filter(function(m){return!S.today||m>mn+30});if(!l.length)return;var s=document.createElement('span');s.textContent=g[0];hrs.appendChild(s);l.forEach(function(m){var b=document.createElement('button');b.type='button';b.textContent=fm(m);b.setAttribute('aria-pressed','false');b.onclick=function(){if(!S.d){days.querySelector('button').click();times()}S.h=m;$$('button',hrs).forEach(function(q){q.setAttribute('aria-pressed',q.textContent===fm(m))});up()};hrs.appendChild(b)})})}
function up(){$('#nb').textContent=S.n;var r=$('#recap'),a=$('#send');if(!S.d||S.h===null){r.textContent=S.d?'Choisissez une heure.':'Choisissez un jour et une heure.';a.classList.add('off');a.removeAttribute('href');a.setAttribute('aria-disabled','true');return}
 var j=S.d.toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long'}),p=S.n+(S.n>1?' personnes':' personne'),n=$('#nom').value.trim();r.textContent='Table pour '+p+', '+j+' à '+fm(S.h)+'.';a.classList.remove('off');a.removeAttribute('aria-disabled');a.href='sms:+33783185949?&body='+encodeURIComponent('Bonjour, je souhaite réserver une table pour '+p+', '+j+' à '+fm(S.h)+(n?', au nom de '+n:'')+'. Merci !')}
$('#less').onclick=function(){S.n=Math.max(1,S.n-1);up()};$('#more').onclick=function(){S.n=Math.min(12,S.n+1);up()};$('#nom').oninput=up;$('#f').onsubmit=function(e){e.preventDefault()};times();up();
})();
