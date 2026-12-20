-- Primeira instalação em projeto Supabase exclusivo e vazio.
begin;
create table public.setores (
  codigo text primary key, palco text not null, nome text not null,
  valor numeric(10,2) not null check (valor>0),
  capacidade integer not null default 500 check (capacidade>=0),
  cota integer not null default 100 check (cota>=0)
);
insert into public.setores(codigo,palco,nome,valor) values
('dunas-0','Dunas','Pista Premium',420),('dunas-1','Dunas','Cadeira inferior',320),
('dunas-2','Dunas','Cadeira superior',220),('dunas-3','Dunas','Setores laterais',160),
('oasis-0','Oásis','Pista Oásis',300),('oasis-1','Oásis','Área conforto',240),
('oasis-2','Oásis','Mezanino',190),('oasis-3','Oásis','Setores laterais',120);

create table public.pedidos (
 id uuid primary key default gen_random_uuid(),
 comprador uuid not null references auth.users(id),
 chave uuid not null, unique(comprador,chave),
 criado timestamptz not null default now(),
 expira timestamptz not null default now()+interval '15 minutes',
 status text not null default 'Pendente' check(status in ('Pendente','Pago','Cancelado','Expirado')),
 total numeric(10,2) not null, itens jsonb not null, codigos uuid[] not null default '{}'
);
create index pedidos_ativos on public.pedidos(status,expira);
alter table public.setores enable row level security;
alter table public.pedidos enable row level security;
revoke all on public.setores,public.pedidos from public,anon,authenticated;
grant select on public.setores to anon,authenticated;
grant select on public.pedidos to authenticated;
create policy catalogo on public.setores for select using(true);
create policy meus_pedidos on public.pedidos for select to authenticated using(comprador=(select auth.uid()));

-- Um único lote de demonstração por duração e setor. Capacidade compartilhada por dia.
create function public.reservar(chave_cliente uuid, cesta jsonb) returns uuid
language plpgsql security definer set search_path='' as $$
declare
 uid uuid := auth.uid(); pid uuid; item jsonb; dados public.setores%rowtype;
 partes text[]; dia int; categoria int; qtd int; preco numeric;
 soma numeric:=18; lista jsonb:='[]'; chave_setor text;
begin
 if uid is null or cesta is null or jsonb_typeof(cesta)<>'array'
    or jsonb_array_length(cesta) not between 1 and 96 then raise exception 'Cesta inválida'; end if;
 perform pg_advisory_xact_lock(710241);
 select id into pid from public.pedidos where comprador=uid and chave=chave_cliente;
 if found then return pid; end if;
 for item in select * from jsonb_array_elements(cesta) loop
   if coalesce(item->>'id','') !~ '^(dunas|oasis)-[0-3]-[0-3]-[0-2]$'
      or coalesce(item->>'q','') !~ '^[1-9][0-9]{0,2}$' then raise exception 'Item inválido'; end if;
   partes:=string_to_array(item->>'id','-');
   chave_setor:=partes[1]||'-'||partes[2];
   select * into strict dados from public.setores where codigo=chave_setor;
   dia:=partes[3]::int; categoria:=partes[4]::int; qtd:=(item->>'q')::int;
   preco:=round(dados.valor*(case when dia=0 then 1 else 0.5 end)*
     (array[1,0.5,0.75])[categoria+1],2);
   if preco is distinct from (item->>'valor')::numeric then raise exception 'Preço alterado. Revise a seleção.'; end if;
   soma:=soma+preco*qtd;
   lista:=lista||jsonb_build_object('setor',chave_setor,'dia',dia,'q',qtd,'valor',preco,
     'palco',dados.palco,'nome',dados.nome,'tipo',(array['Inteira','Meia','Social'])[categoria+1],
     'data',(array['Passe de 3 dias','12 SET','13 SET','14 SET'])[dia+1]);
 end loop;
 insert into public.pedidos(comprador,chave,total,itens) values(uid,chave_cliente,soma,lista) returning id into pid;
 if exists (
   with ocupacao as (
     select a->>'setor' setor,(a->>'dia')::int d,(a->>'q')::int q
     from public.pedidos p cross join lateral jsonb_array_elements(p.itens) a
     where p.status='Pago' or (p.status='Pendente' and p.expira>clock_timestamp())
   )
   select 1 from ocupacao o join public.setores s on s.codigo=o.setor
     group by s.codigo,o.d having sum(o.q)>s.cota
   union all
   select 1 from ocupacao o join public.setores s on s.codigo=o.setor
     cross join generate_series(1,3) data_evento
     where o.d in (0,data_evento) group by s.codigo,data_evento having sum(o.q)>s.capacidade
 ) then raise exception 'Sem vagas para a seleção'; end if;
 return pid;
end $$;

create function public.simular(pedido uuid, resultado text) returns text
language plpgsql security definer set search_path='' as $$
declare p public.pedidos%rowtype; novo text;
begin
 perform pg_advisory_xact_lock(710241);
 select * into strict p from public.pedidos where id=pedido and comprador=auth.uid() for update;
 if p.status<>'Pendente' then return p.status; end if;
 if clock_timestamp()>=p.expira then novo:='Expirado';
 elsif resultado='Recusado' then return 'Recusado';
 elsif resultado in ('Pago','Cancelado') then novo:=resultado;
 else raise exception 'Resultado inválido'; end if;
 update public.pedidos set status=novo,codigos=case when novo='Pago' then
   array(select gen_random_uuid() from jsonb_array_elements(p.itens) a
   cross join lateral generate_series(1,(a->>'q')::int)) else '{}'::uuid[] end
 where id=p.id;
 return novo;
end $$;
revoke execute on function public.reservar(uuid,jsonb), public.simular(uuid,text) from public,anon;
grant execute on function public.reservar(uuid,jsonb), public.simular(uuid,text) to authenticated;
commit;
