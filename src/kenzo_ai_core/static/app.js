const CHAIRS=["Estrategista-Chefe","Brand","Posicionamento","Formato Único","Fator Viciante","Conteúdo","Copywriter","Roteirista","Diretor de Criação","Diretor de Arte","Designer","Reels","Instagram","Carrosséis","Vídeo","Influência","Distribuição","Growth","Funil","CRM/Pré-vendas","Atendimento/Experiência","Campanhas","Canais","Dados/Analytics","Negócios","Orçamentista","Contador/Finanças","Patrimônio","Clínico Odonto/HOF","Compliance","Consolidador"];
const SUBS=["Estratégia","Conteúdo","Posicionamento","CRM e Pré-vendas","Atendimento","Retenção","Métricas","Jurídico e Compliance"];
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
$("#chairs").innerHTML=CHAIRS.map(c=>`<span>${c}</span>`).join("");
$("#subs").innerHTML=SUBS.map(c=>`<span>${c}</span>`).join("");

function show(name){
  $$(".screen").forEach(e=>e.classList.toggle("active",e.id==="screen-"+name));
  $$("[data-screen]").forEach(b=>b.classList.toggle("active",b.dataset.screen===name));
  window.scrollTo({top:0});
  if(name==="assistente")$("#assistantPrompt").focus();
}
$$("[data-screen]").forEach(b=>b.addEventListener("click",()=>show(b.dataset.screen)));

function mcpToken(){return sessionStorage.getItem("kenzo_token")||"";}
function apiToken(){return sessionStorage.getItem("kenzo_api_token")||mcpToken();}
async function mcp(method,params={}){
  const headers={"Content-Type":"application/json"};
  if(mcpToken())headers.Authorization="Bearer "+mcpToken();
  const r=await fetch("/mcp",{method:"POST",headers,body:JSON.stringify({jsonrpc:"2.0",id:Date.now(),method,params})});
  if(!r.ok)throw new Error("MCP HTTP "+r.status+(r.status===401?" — token ausente ou inválido (Configuração).":r.status===503?" — token do servidor não configurado.":""));
  const data=await r.json(); if(data.error)throw new Error(data.error.message||"erro MCP"); return data.result;
}
function render(el,data){
  el.replaceChildren();
  const items=Array.isArray(data)?data:(data&&data.items);
  if(Array.isArray(items)){
    if(!items.length){const p=document.createElement("p");p.textContent="Nenhum registro cadastrado ainda. Vazio não significa auditado.";el.append(p);return;}
    items.forEach(item=>{
      const article=document.createElement("article");
      const heading=document.createElement("h3");
      heading.textContent=item.name||item.component_id||item.memory_id||item.id||"item";
      const pre=document.createElement("pre");pre.textContent=JSON.stringify(item,null,2);
      article.append(heading,pre);el.append(article);
    });
    return;
  }
  const pre=document.createElement("pre");pre.textContent=JSON.stringify(data,null,2);el.append(pre);
}
$$("[data-mcp]").forEach(b=>b.addEventListener("click",async()=>{
  const out=document.getElementById(b.dataset.target);out.textContent="Consultando via MCP…";
  try{
    const res=await mcp("tools/call",{name:b.dataset.mcp,arguments:{}});
    if(res.isError)throw new Error(res.content?.[0]?.text||"erro da ferramenta");
    render(out,res.structuredContent??JSON.parse(res.content[0].text));
  }catch(e){out.textContent=e.message;}
}));

function appendChatMessage(role,text){
  const bubble=document.createElement("div");
  bubble.className="chat-message "+role;
  bubble.textContent=text;
  $("#chatMessages").append(bubble);
  bubble.scrollIntoView({block:"nearest",behavior:"smooth"});
}
$("#assistantForm").addEventListener("submit",async event=>{
  event.preventDefault();
  const prompt=$("#assistantPrompt").value.trim();
  if(!prompt)return;
  appendChatMessage("user",prompt);
  $("#assistantPrompt").value="";
  const button=$("#sendAssistant"),status=$("#assistantStatus");
  button.disabled=true;status.textContent="A IA está analisando…";
  try{
    const headers={"Content-Type":"application/json"};
    if(apiToken())headers.Authorization="Bearer "+apiToken();
    const response=await fetch("/api/v1/assistant/consult",{
      method:"POST",headers,body:JSON.stringify({prompt,context:""})
    });
    const payload=await response.json().catch(()=>({}));
    if(!response.ok){
      const message=typeof payload.detail==="string"?payload.detail:
        response.status===401?"Token da API ausente ou inválido. Confira Configuração.":
        response.status===503?"O modelo de IA ainda não foi configurado no servidor.":
        response.status===502?"O provedor de IA está indisponível no momento.":"Falha ao consultar o assistente.";
      throw new Error(message);
    }
    appendChatMessage("assistant",payload.answer||"O provedor não retornou uma resposta.");
    status.textContent="Consulta concluída · somente leitura";
  }catch(error){
    appendChatMessage("system","Não foi possível concluir a consulta: "+error.message);
    status.textContent="Verifique a configuração e tente novamente.";
  }finally{
    button.disabled=false;$("#assistantPrompt").focus();
  }
});

async function boot(){
  try{
    const r=await fetch("/health"),d=await r.json();
    $("#conn").textContent=d.status==="healthy"?"online":"atenção";
    $("#healthCard").textContent="Serviço saudável. MCP somente leitura em /mcp.";
  }catch{
    $("#conn").textContent="offline";$("#healthCard").textContent="Sem conexão com o serviço agora.";
  }
  try{
    const res=await mcp("tools/list");
    $("#toolsList").replaceChildren();
    res.tools.forEach(tool=>{
      const li=document.createElement("li"),strong=document.createElement("strong");
      strong.textContent=tool.name;li.append(strong,document.createTextNode(" — "+tool.description));$("#toolsList").append(li);
    });
  }catch(e){$("#toolsList").textContent=e.message;}
}
$("#saveToken").addEventListener("click",()=>{
  sessionStorage.setItem("kenzo_token",$("#tokenInput").value.trim());
  $("#tokenInput").value="";boot();
});
$("#saveApiToken").addEventListener("click",()=>{
  sessionStorage.setItem("kenzo_api_token",$("#apiTokenInput").value.trim());
  $("#apiTokenInput").value="";
  $("#assistantStatus").textContent="Token da API guardado nesta sessão.";
});
$("#clearToken").addEventListener("click",()=>{
  sessionStorage.removeItem("kenzo_token");sessionStorage.removeItem("kenzo_api_token");boot();
});
let deferred;
window.addEventListener("beforeinstallprompt",e=>{e.preventDefault();deferred=e;$("#installBtn").hidden=false;});
$("#installBtn").addEventListener("click",async()=>{
  if(deferred){deferred.prompt();await deferred.userChoice;deferred=null;$("#installBtn").hidden=true;}
});
if("serviceWorker" in navigator)navigator.serviceWorker.register("/sw.js").catch(()=>{});
boot();
