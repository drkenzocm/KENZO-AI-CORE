const CHAIRS=["Estrategista-Chefe","Brand","Posicionamento","Formato Único","Fator Viciante","Conteúdo","Copywriter","Roteirista","Diretor de Criação","Diretor de Arte","Designer","Reels","Instagram","Carrosséis","Vídeo","Influência","Distribuição","Growth","Funil","CRM/Pré-vendas","Atendimento/Experiência","Campanhas","Canais","Dados/Analytics","Negócios","Orçamentista","Contador/Finanças","Patrimônio","Clínico Odonto/HOF","Compliance","Consolidador"];
const SUBS=["Estratégia","Conteúdo","Posicionamento","CRM e Pré-vendas","Atendimento","Retenção","Métricas","Jurídico e Compliance"];
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
$("#chairs").innerHTML=CHAIRS.map(c=>`<span>${c}</span>`).join("");
$("#subs").innerHTML=SUBS.map(c=>`<span>${c}</span>`).join("");
function show(name){$$(".screen").forEach(e=>e.classList.toggle("active",e.id==="screen-"+name));
$$("[data-screen]").forEach(b=>b.classList.toggle("active",b.dataset.screen===name));window.scrollTo({top:0});}
$$("[data-screen]").forEach(b=>b.addEventListener("click",()=>show(b.dataset.screen)));
function token(){return sessionStorage.getItem("kenzo_token")||"";}
async function mcp(method,params={}){
  const headers={"Content-Type":"application/json"}; if(token())headers.Authorization="Bearer "+token();
  const r=await fetch("/mcp",{method:"POST",headers,body:JSON.stringify({jsonrpc:"2.0",id:Date.now(),method,params})});
  if(!r.ok)throw new Error("MCP HTTP "+r.status+(r.status===401?" — token ausente ou inválido (Configuração).":r.status===503?" — token do servidor não configurado.":""));
  const data=await r.json(); if(data.error)throw new Error(data.error.message||"erro MCP"); return data.result;
}
function render(el,data){
  const items=Array.isArray(data)?data:(data&&data.items);
  if(Array.isArray(items)){
    el.innerHTML=items.length?items.map(i=>`<article><h3>${i.name||i.component_id||i.memory_id||i.id||"item"}</h3><pre>${JSON.stringify(i,null,2)}</pre></article>`).join(""):"<p>Nenhum registro cadastrado ainda. Vazio não significa auditado.</p>";
  }else el.innerHTML=`<pre>${JSON.stringify(data,null,2)}</pre>`;
}
$$("[data-mcp]").forEach(b=>b.addEventListener("click",async()=>{
  const out=document.getElementById(b.dataset.target); out.textContent="Consultando via MCP…";
  try{const res=await mcp("tools/call",{name:b.dataset.mcp,arguments:{}});
    if(res.isError)throw new Error(res.content?.[0]?.text||"erro da ferramenta");
    render(out,res.structuredContent??JSON.parse(res.content[0].text));
  }catch(e){out.textContent=e.message;}
}));
async function boot(){
  try{const r=await fetch("/health");const d=await r.json();
    $("#conn").textContent=d.status==="healthy"?"online":"atenção";
    $("#healthCard").textContent="Serviço saudável. MCP somente leitura em /mcp.";
  }catch{$("#conn").textContent="offline";$("#healthCard").textContent="Sem conexão com o serviço agora.";}
  try{const res=await mcp("tools/list");
    $("#toolsList").innerHTML=res.tools.map(t=>`<li><strong>${t.name}</strong> — ${t.description}</li>`).join("");
  }catch(e){$("#toolsList").innerHTML=`<li>${e.message}</li>`;}
}
$("#saveToken").addEventListener("click",()=>{sessionStorage.setItem("kenzo_token",$("#tokenInput").value.trim());$("#tokenInput").value="";boot();alert("Token guardado só nesta sessão.");});
$("#clearToken").addEventListener("click",()=>{sessionStorage.removeItem("kenzo_token");boot();});
let deferred;window.addEventListener("beforeinstallprompt",e=>{e.preventDefault();deferred=e;$("#installBtn").hidden=false;});
$("#installBtn").addEventListener("click",async()=>{if(deferred){deferred.prompt();await deferred.userChoice;deferred=null;$("#installBtn").hidden=true;}});
if("serviceWorker" in navigator)navigator.serviceWorker.register("/sw.js").catch(()=>{});
boot();
