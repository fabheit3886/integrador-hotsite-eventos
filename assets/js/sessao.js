// Preencha somente com a URL e a chave publicável do projeto CajuFestival.
const configCaju = { url: '', chave: '' }
const conectado = Boolean(configCaju.url || configCaju.chave)
const banco = conectado && configCaju.url && configCaju.chave && window.supabase
  ? window.supabase.createClient(configCaju.url, configCaju.chave)
  : null
