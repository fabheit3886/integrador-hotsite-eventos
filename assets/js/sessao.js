// Configuração pública com a URL e a chave publicável do projeto CajuFestival.
const configCaju = { url: 'https://fniyhzicvbfmzmfvltie.supabase.co', chave: 'sb_publishable_wY7fDdazsQutePV0ef6ONQ_GAaNEsiN' }
const conectado = Boolean(configCaju.url || configCaju.chave)
const banco = conectado && configCaju.url && configCaju.chave && window.supabase
  ? window.supabase.createClient(configCaju.url, configCaju.chave)
  : null
