const params = new URLSearchParams(location.search)
const moeda = new Intl.NumberFormat('pt-BR',{style:'currency',currency:'BRL'})
const links = [['index.html#palcos','Line-up'],['mapa.html','Mapa'],['ingressos.html','Ingressos'],['index.html#sobre','Quem somos'],['perfil.html','Meu perfil']]
function ler(chave) {
  try {
    const valor = JSON.parse(localStorage.getItem('caju.'+chave))
    return Array.isArray(valor) ? valor : []
  } catch { return [] }
}
function salvar(chave,valor) {
  localStorage.setItem('caju.'+chave,JSON.stringify(valor))
}
const app = Vue.createApp({
  data: () => ({
    palcos, cores, categorias, duracoes, slide:0, tempo:{}, foco:null,
    palco: params.get('palco')==='oasis'?'oasis':'dunas',
    setor: ['0','1','2','3'].includes(params.get('setor'))?Number(params.get('setor')):0,
    etapa:false, dia:0, categoria:0, cesta:ler('cesta'), pedidos:conectado?[]:ler('pedidos'), conectado, usuario:null, email:'', senha:'', nome:'', cadastro:false, erro:'', ocupado:false,
    aviso:'', agora: Date.now()
  }),
  computed:{
    atual(){ return this.palcos[this.palco] },
    areas(){ return this.palco==='dunas'?formas.slice(0,4):formas.slice(4) },
    selecionado(){ return this.atual.setores[this.setor] },
    quantidade(){ return this.cesta.reduce((n,i)=>n+i.q,0) },
    subtotal(){ return this.cesta.reduce((n,i)=>n+i.q*i.valor,0) },
    valor(){ return this.preco(this.categoria) }
  },
  methods:{
    dinheiro(n){ return moeda.format(n) },
    preco(i){ return this.selecionado[1]*categorias[i][1]/(this.dia?2:1) },
    trocar(key){ this.palco=key; this.setor=0; this.etapa=false; this.dia=this.categoria=0 },
    adicionar(){
      const id=[this.palco,this.setor,this.dia,this.categoria].join('-')
      const item=this.cesta.find(i=>i.id===id)
      if(item) item.q++
      else this.cesta.push({id,q:1,palco:this.atual.nome,nome:this.selecionado[0],
        data:duracoes[this.dia],tipo:categorias[this.categoria][0],valor:this.valor})
      salvar('cesta',this.cesta)
      location.assign('carrinho.html')
    },
    ajustar(item,q){
      if(q>0) item.q=q
      else this.cesta=this.cesta.filter(i=>i.id!==item.id)
      salvar('cesta',this.cesta)
    },
    async carregar(){
      if(!conectado) return
      if(!banco) throw new Error('Verifique a configuração do Supabase.')
      const {data,error}=await banco.auth.getSession()
      if(error) throw error
      this.usuario=data.session?.user || null
      if(!this.usuario) return
      const res=await banco.from('pedidos').select('*').order('criado',{ascending:false})
      if(res.error) throw res.error
      this.pedidos=res.data
    },
    async autenticar(){
      if(!banco || this.ocupado) return
      this.ocupado=true
      try {
        const cred={email:this.email,password:this.senha}
        const {data,error}=this.cadastro
          ? await banco.auth.signUp({...cred,options:{data:{nome:this.nome},emailRedirectTo:location.href}})
          : await banco.auth.signInWithPassword(cred)
        if(error) throw error
        if(!data.session){this.aviso='Confirme o cadastro pelo e-mail.';return}
        location.assign(this.quantidade?'carrinho.html':'perfil.html')
      } finally {this.ocupado=false}
    },
    async sair(){
      const {error}=await banco.auth.signOut()
      if(error) throw error
      salvar('cesta',[])
      location.assign('index.html')
    },
    async reservar(){
      if(!this.quantidade) return
      if(this.ocupado) return
      if(conectado){
        if(!banco) throw new Error('Banco indisponível.')
        if(!this.usuario){location.assign('perfil.html');return}
        this.ocupado=true
        try {
          const chave='caju.reserva.'+this.usuario.id
          const itens=JSON.stringify(this.cesta)
          const anterior=JSON.parse(sessionStorage.getItem(chave)||'{}')
          const id=anterior.itens===itens?anterior.id:crypto.randomUUID()
          sessionStorage.setItem(chave,JSON.stringify({itens,id}))
          const {error}=await banco.rpc('reservar',{chave_cliente:id,cesta:this.cesta})
          if(error) throw error
          sessionStorage.removeItem(chave)
          salvar('cesta',[])
          location.assign('perfil.html')
        } finally {this.ocupado=false}
        return
      }
      this.pedidos.unshift({id:Date.now(),itens:this.cesta,total:this.subtotal+18,status:'Pendente'})
      salvar('pedidos',this.pedidos)
      salvar('cesta',[])
      location.assign('perfil.html')
    },
    estado(p){ return p.status==='Pendente' && this.agora>=(p.expira?Date.parse(p.expira):p.id+900000)?'Expirado':p.status },
    async resolver(p,status){
      if(conectado){
        const {error,data}=await banco.rpc('simular',{pedido:p.id,resultado:status})
        if(error) throw error
        this.aviso=data==='Recusado'?'Pagamento recusado. Tente novamente.':''
        await this.carregar()
        return
      }
      this.agora=Date.now()
      if(this.estado(p)!=='Pendente') return
      if(status==='Recusado'){ this.aviso='Pagamento recusado. Tente novamente.'; return }
      this.aviso=''
      if(status==='Pago') p.codigos=p.itens.flatMap(i=>Array.from({length:i.q},()=>crypto.randomUUID()))
      p.status=status
      salvar('pedidos',this.pedidos)
    },
    contar(){
      this.agora=Date.now()
      const n=Math.max(0,Math.ceil((Date.parse('2027-09-12T18:00:00Z')-this.agora)/60000))
      const pad=x=>String(Math.floor(x)).padStart(2,'0')
      this.tempo={dias:pad(n/1440),horas:pad(n/60%24),minutos:pad(n%60)}
    }
  },
  mounted(){this.contar();this.timer=setInterval(()=>this.contar(),1000);return this.carregar()},
  beforeUnmount(){clearInterval(this.timer)}
})
app.component('caju-nav',{
  props:['total'],data:()=>({links}),
  template:`<header class="border-b border-base-300">
  <nav class="navbar relative mx-auto max-w-[90%] gap-3 px-0 py-4" aria-label="Principal">
    <a href="index.html" class="mr-auto"><img src="assets/icons/logo-header.svg" alt="Caju" class="w-24 md:w-36"></a>
    <div class="hidden gap-5 pr-6 font-bold lg:flex lg:gap-10">
      <a v-for="l in links" class="nav-link" :href="l[0]">{{l[1]}}</a>
    </div>
    <a class="btn btn-neutral" href="carrinho.html">Carrinho · {{total}}</a>
    <details class="dropdown dropdown-end lg:hidden"><summary class="btn btn-primary">Menu</summary>
      <ul class="menu dropdown-content z-20 mt-2 w-52 rounded-box bg-base-200 p-3 shadow-xl">
        <li v-for="l in links"><a :href="l[0]" @click="$event.target.closest('details').open=false">{{l[1]}}</a></li>
      </ul>
    </details>
  </nav></header>`
})
app.component('retrato',{
  props:{artista:Array,principal:Boolean},
  template:`<figure class="relative mx-auto" :class="principal?'w-[min(70vw,39vh,350px)]':'w-full max-w-72'">
  <img class="aspect-[547/749] w-full object-contain" :src="'assets/artistas/'+artista[1]+'.png'" alt="">
  <figcaption class="absolute -inset-x-[6%] bottom-[3%] rounded-lg bg-secondary py-3 text-center font-bold uppercase" :class="principal?'text-3xl md:text-4xl':'text-[clamp(.86rem,3vw,1.7rem)]'">{{artista[0]}}</figcaption>
  </figure>`
})
app.config.errorHandler=(error,vm)=>{
  vm.$root.erro=error.message || 'Não foi possível concluir a operação.'
}
app.mount('#app')
