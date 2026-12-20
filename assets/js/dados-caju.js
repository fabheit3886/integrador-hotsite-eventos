const formas = [
  [
    "M300 160H520V330H300Z",
    "410",
    "242"
  ],
  [
    "M127 342H693Q668 408 561 408H259Q152 408 127 342Z",
    "410",
    "374"
  ],
  [
    "M55 133C55 56 137 10 240 10H580C683 10 765 56 765 133V327C765 410 684 478 580 478H240C136 478 55 410 55 327Z M107 136V319C107 385 172 420 248 420H572C648 420 713 385 713 319V136C713 91 650 63 578 63H242C170 63 107 91 107 136Z",
    "410",
    "37"
  ],
  [
    "M120 139Q120 76 250 76H287V330H120Z M533 76H570Q700 76 700 139V330H533Z",
    "200",
    "209"
  ],
  [
    "M275 144Q410 194 545 144L603 254Q410 337 217 254Z",
    "410",
    "225"
  ],
  [
    "M211 267Q410 354 609 267L652 341Q410 453 168 341Z",
    "410",
    "351"
  ],
  [
    "M160 354Q410 473 660 354L693 410Q410 548 127 410Z",
    "410",
    "445"
  ],
  [
    "M42 278L197 102L263 138L155 335Z M623 102L778 278L665 335L557 138Z",
    "165",
    "208"
  ]
]
const palcos = {
  dunas: {
    nome:'Dunas', tipo:'Principal',
    artistas:[['Alee','alee'],['L7NNON','l7nnon'],['Alceu Valença','alceu']],
    setores:[['Pista Premium',420,'Na frente do palco, no gramado.'],
      ['Cadeira inferior',320,'Assento perto da pista.'],
      ['Cadeira superior',220,'Vista panorâmica da arena.'],
      ['Setores laterais',160,'Vista lateral do palco principal.']]
  },
  oasis: {
    nome:'Oásis', tipo:'Secundário',
    artistas:[['2ZDINIZZ','2zdinizz'],['Pumapjl','pumapjl'],['Big Rush','bigrush']],
    setores:[['Pista Oásis',300,'Em pé, junto ao palco.'],
      ['Área conforto',240,'Mais espaço para circular.'],
      ['Mezanino',190,'Vista elevada dos shows.'],
      ['Setores laterais',120,'Acesso pelas laterais do palco.']]
  }
}
const cores = ['#f1ab4e','#eb807a','#b5a2ea','#ffecad']
const categorias = [['Inteira',1,'Sem condição adicional'],['Meia',0.5,'Apresente o comprovante'],['Social',0.75,'Leve 1 kg de alimento não perecível']]
const duracoes = ['Passe de 3 dias','12 SET','13 SET','14 SET']
