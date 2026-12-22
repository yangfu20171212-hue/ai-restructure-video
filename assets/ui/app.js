function renderAt(t){
  let sc=SCENES[SCENES.length-1];
  for(const s of SCENES){ if(t>=s.fa/30 && t<s.fb/30){ sc=s; break; } }
  const fn='scene_'+sc.id;
  let html;
  try{
    html=(typeof window[fn]==='function')?window[fn](t):demoShell(t,{overline:'WIP',h1:fn+' 未定义',body:'',steps:[]});
  }catch(e){
    html=demoShell(t,{overline:'WIP',h1:fn+' · '+e.message,body:'',steps:[]});
  }
  document.getElementById('root').innerHTML=html;
  return sc.id;
}
