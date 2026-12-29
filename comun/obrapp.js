/* obrapp · funciones compartidas por el menú de proyectos y los módulos (bitácora, presupuesto…).
   Todos viven en el mismo sitio, así que comparten el almacenamiento del navegador. */
window.OBRAPP=(()=>{
  const K='obrapp:proyectos';
  const leer=()=>{try{const d=JSON.parse(localStorage.getItem(K));if(d&&Array.isArray(d.lista))return d}catch(e){}return{v:1,lista:[]}};
  const escribir=d=>{try{localStorage.setItem(K,JSON.stringify(d));return true}catch(e){return false}};
  const PID=new URLSearchParams(location.search).get('proyecto');
  const proyecto=(id=PID)=>leer().lista.find(p=>p.id===id)||null;
  const CAMPOS=['nombre','ubic','contrato','cliente','contratista','supervisor','residente','inicio','fin','estado','desc'];
  // Un módulo avisa que cambiaron los datos de la obra: se copian al proyecto.
  function actualizarDatos(id,datos){
    const d=leer(),p=d.lista.find(x=>x.id===id);if(!p)return;let cambio=false;
    CAMPOS.concat('portada').forEach(k=>{if(datos[k]!==undefined&&datos[k]!==p.datos[k]){p.datos[k]=datos[k];cambio=true}});
    if(cambio){p.mod=Date.now();escribir(d)}
  }
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  // Barra para volver al proyecto o al menú principal desde cualquier módulo.
  function barra(modulo){
    if(!PID)return;const p=proyecto();
    const st=document.createElement('style');st.textContent=`.obp{background:#1f2815;color:#D6E0C6;font:600 14px Barlow,system-ui,sans-serif;display:flex;align-items:center;gap:6px;padding:6px max(3vw,10px);border-bottom:2px solid #F57C00}
      .obp a{display:inline-flex;align-items:center;gap:6px;min-height:38px;padding:0 12px;border-radius:10px;color:#fff;text-decoration:none;background:#475A2E;white-space:nowrap}
      .obp a:focus-visible{outline:3px solid #F57C00;outline-offset:2px}.obp span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:center;color:#A5B68A}
      .obp svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}`;
    document.head.appendChild(st);
    const b=document.createElement('nav');b.className='obp';b.setAttribute('aria-label','Navegación de obrapp');
    b.innerHTML=`<a href="../index.html#/p/${encodeURIComponent(PID)}"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>Proyecto</a><span>${esc(p?p.datos.nombre:'')} · ${esc(modulo)}</span><a href="../index.html#/" aria-label="Menú principal"><svg viewBox="0 0 24 24"><path d="M3 11l9-7 9 7M5 10v10h14V10"/></svg>Inicio</a>`;
    document.body.prepend(b);
  }
  // Gesto para regresar: deslizar el dedo desde la orilla izquierda hacia la derecha (como en el iPhone).
  // En el navegador normal el teléfono ya tiene su propio gesto; este se activa en la app instalada,
  // dentro de Claude y en tabletas, donde no hay uno.
  function gestoAtras(accion,opc={}){
    if(!('ontouchstart' in window)&&!(navigator.maxTouchPoints>0))return;
    const enNavegador=!(matchMedia('(display-mode: standalone)').matches||navigator.standalone||window.top!==window.self);
    if(enNavegador&&/iPhone|iPad|iPod/.test(navigator.userAgent)&&!opc.siempre)return; // Safari ya lo hace
    const ORILLA=28,UMBRAL=90;let x0=0,y0=0,dx=0,activo=false;
    const st=document.createElement('style');st.textContent=`.obg{position:fixed;left:0;top:50%;z-index:99;width:56px;height:56px;margin-top:-28px;border-radius:50%;background:#2E3A1F;color:#fff;display:grid;place-items:center;box-shadow:0 6px 18px rgba(0,0,0,.35);transform:translateX(-60px);opacity:0;pointer-events:none;transition:background .15s}
      .obg.listo{background:#F57C00}.obg svg{width:26px;height:26px;fill:none;stroke:currentColor;stroke-width:2.5;stroke-linecap:round;stroke-linejoin:round}.obg.suelta{transition:transform .2s,opacity .2s,background .15s}`;
    document.head.appendChild(st);
    const ind=document.createElement('div');ind.className='obg';ind.setAttribute('aria-hidden','true');ind.innerHTML='<svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>';
    document.body.appendChild(ind);
    const reset=()=>{activo=false;ind.classList.add('suelta');ind.classList.remove('listo');ind.style.transform='translateX(-60px)';ind.style.opacity=0};
    addEventListener('touchstart',e=>{
      const t=e.touches[0];if(e.touches.length>1||t.clientX>ORILLA)return;
      if(e.target.closest&&e.target.closest('canvas,.stage,.ed,input[type=range],.visor'))return;
      if(opc.puede&&!opc.puede())return;
      x0=t.clientX;y0=t.clientY;dx=0;activo=true;ind.style.top=Math.min(innerHeight-60,Math.max(60,y0))+'px';ind.classList.remove('suelta');
    },{passive:true});
    addEventListener('touchmove',e=>{if(!activo)return;const t=e.touches[0];dx=t.clientX-x0;const dy=Math.abs(t.clientY-y0);
      if(dy>50&&dy>dx){reset();return}
      const d=Math.max(0,Math.min(dx,UMBRAL+30));ind.style.transform=`translateX(${d*0.8-50}px)`;ind.style.opacity=Math.min(1,d/50);
      ind.classList.toggle('listo',dx>=UMBRAL)},{passive:true});
    const fin=()=>{if(!activo)return;const ok=dx>=UMBRAL;reset();if(ok){try{navigator.vibrate&&navigator.vibrate(12)}catch(e){}accion()}};
    addEventListener('touchend',fin,{passive:true});addEventListener('touchcancel',reset,{passive:true});
  }
  // Un módulo avisa que hubo un cambio en el proyecto (para saber qué sincronizar).
  function tocar(id=PID){if(!id)return;const d=leer(),p=d.lista.find(x=>x.id===id);if(!p)return;p.mod=Date.now();escribir(d)}
  return {PID,K,leer,escribir,proyecto,actualizarDatos,barra,CAMPOS,gestoAtras,tocar};
})();
