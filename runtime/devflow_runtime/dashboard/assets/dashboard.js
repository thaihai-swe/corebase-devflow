
const all = selector => [...document.querySelectorAll(selector)];
const search = document.querySelector('input');
const modal = document.querySelector('dialog');
const historyKeys = [];
function filter(){
  const query = search.value.toLowerCase().trim();
  const current = document.querySelector('section:not([hidden])');
  const items = [...current.querySelectorAll('article,.branch,tbody tr,details,.note')];
  for(const item of items) item.hidden = !item.textContent.toLowerCase().includes(query);
  for(const group of current.querySelectorAll('.group')) group.hidden = !group.querySelector('article:not([hidden])');
  document.querySelector('#none').hidden = !query || items.some(i=>!i.hidden);
}
function view(){
  const id = location.hash.slice(1);
  const name = document.getElementById(id)?.closest('section')?.id || all('section')[0].id;
  for(const el of all('section')) el.hidden = el.id !== name;
  for(const el of all('nav a')){
    if(el.hash === '#'+name) el.setAttribute('aria-current','page'); else el.removeAttribute('aria-current');
  }
  search.value=''; search.placeholder='Search '+name.toLowerCase()+'…';filter();
  if(document.getElementById(id)?.matches('details')) document.getElementById(id).open=true;
  else window.scrollTo(0,0);
}
function inspect(key){
  const source=document.getElementById(key);
  modal.querySelector('h2').textContent=source.querySelector('summary').firstChild.textContent;
  modal.querySelector('.body').replaceChildren(source.querySelector('.info').cloneNode(true));
  modal.querySelector('.back').hidden=historyKeys.length<2;
  if(!modal.open) modal.showModal();
  modal.scrollTop=0; modal.querySelector('.close').focus();
}
document.addEventListener('click', e=>{
  const a=e.target.closest('a');
  if(!a || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  if(a.hash.startsWith('#n')){e.preventDefault();historyKeys.push(a.hash.slice(1));inspect(historyKeys.at(-1));}
  else if(a.hash===location.hash){e.preventDefault();view();}
});
modal.querySelector('.close').onclick=()=>modal.close();
modal.querySelector('.back').onclick=()=>{historyKeys.pop();inspect(historyKeys.at(-1));};
modal.onclose=()=>historyKeys.length=0;
document.querySelector('#print').onclick=()=>window.print();
search.hidden=false;search.oninput=filter;
window.addEventListener('hashchange',view);view();
