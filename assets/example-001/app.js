function renderAt(t){
  let sc=SCENES[SCENES.length-1];
  for(const s of SCENES){ if(t>=s.fa/30 && t<s.fb/30){ sc=s; break; } }
  let html='';
  const call=(fn)=>{ try{ return window[fn](t); }catch(e){ return demoShell(t,{overline:'WIP',h1:fn+' '+e.message,body:''}); } };
  switch(sc.id){
    case 's0': html=call('scene_s0'); break;
    case 's1': html=call('scene_s1'); break;
    case 's2': html=call('scene_s2'); break;
    case 's3': html=call('scene_s3'); break;
    case 's4': html=call('scene_s4'); break;
    case 's5': html=call('scene_s5'); break;
    case 's6': html=call('scene_s6'); break;
    case 's7': html=call('scene_s7'); break;
    case 's8': html=call('scene_s8'); break;
    case 's9': html=call('scene_s9'); break;
    case 's10': html=call('scene_s10'); break;
    case 's11': html=call('scene_s11'); break;
    case 's12': html=call('scene_s12'); break;
    case 's13': html=call('scene_s13'); break;
    case 's14': html=call('scene_s14'); break;
  }
  document.getElementById('root').innerHTML=html;
  return sc.id;
}
