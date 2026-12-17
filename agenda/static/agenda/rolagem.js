// Animações que acompanham a rolagem da página inicial.
//
// A ideia: o JavaScript só MEDE quanto cada seção já andou na tela e guarda
// esse número numa variável de CSS, a --p (de 0 a 1). Quem DESENHA é o CSS,
// por exemplo: rotate: calc(var(--p) * 140deg). Assim a animação anda junto
// com o dedo/rodinha do mouse: rolou para cima, ela volta.
//
// Quem pediu "menos movimento" nas configurações do sistema não recebe as
// animações que se mexem: só a barra de progresso e o destaque do ritual.

const reduzir = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const raiz = document.documentElement;

// Prende um número entre 0 e 1 (ex.: -0.3 vira 0; 1.7 vira 1).
const limitar = (valor) => Math.min(1, Math.max(0, valor));


// ---------- 1. Progresso de cada seção (--p) ----------
// O "modo" vem do HTML: data-rolagem="saida", "meio" ou vazio.
function medir(el, modo) {
    const caixa = el.getBoundingClientRect();   // posição do elemento na tela agora
    const tela = window.innerHeight;

    if (modo === 'saida') {
        // 0 com a página no topo; 1 quando a seção inteira saiu por cima
        return limitar(-caixa.top / caixa.height);
    }
    if (modo === 'fixo') {
        // Seções com conteúdo grudado (sticky): 0 quando a seção encosta no
        // topo da tela; 1 quando o fim dela chega ao fim da tela
        return limitar(-caixa.top / (caixa.height - tela));
    }
    if (modo === 'meio') {
        // Quanto do elemento já passou da linha do meio da tela
        return limitar((tela / 2 - caixa.top) / caixa.height);
    }
    // Padrão: 0 quando o topo aparece embaixo; 1 quando o fim some em cima
    return limitar((tela - caixa.top) / (tela + caixa.height));
}

const secoes = document.querySelectorAll('[data-rolagem]');


// ---------- 2. Texto que "pega tinta" palavra por palavra ----------
// Cada palavra vira um <span class="palavra">. Conforme o parágrafo sobe
// na tela, mais palavras ganham a classe .acesa (o CSS escurece).
const paragrafos = reduzir ? [] : [...document.querySelectorAll('[data-palavras]')].map((p) => {
    const palavras = p.textContent.trim().split(/\s+/);
    p.textContent = '';
    const spans = palavras.map((palavra) => {
        const span = document.createElement('span');
        span.className = 'palavra';
        span.textContent = palavra;
        p.append(span, ' ');
        return span;
    });
    return { p, spans };
});

function pintarPalavras({ p, spans }) {
    const caixa = p.getBoundingClientRect();
    const tela = window.innerHeight;
    // Começa quando o topo do parágrafo chega a 85% da tela,
    // termina quando o fim dele chega à metade.
    const quanto = limitar((tela * 0.85 - caixa.top) / (caixa.height + tela * 0.35));
    const acesas = Math.round(quanto * spans.length);
    spans.forEach((span, i) => span.classList.toggle('acesa', i < acesas));
}


// ---------- 3. Ritual: a etapa no meio da tela acende ----------
const etapas = [...document.querySelectorAll('.ritual-etapa')];
const numeroRitual = document.querySelector('[data-ritual-numero]');
let etapaAtual = -1;

function acenderEtapa() {
    const linha = window.innerHeight * 0.55;   // um pouco abaixo do meio
    let atual = 0;
    etapas.forEach((etapa, i) => {
        const passou = etapa.getBoundingClientRect().top < linha;
        etapa.classList.toggle('passou', passou);
        if (passou) atual = i;
    });
    etapas.forEach((etapa, i) => etapa.classList.toggle('ativo', i === atual));

    // Troca o número romano grande só quando a etapa muda
    if (numeroRitual && atual !== etapaAtual) {
        etapaAtual = atual;
        numeroRitual.textContent = etapas[atual].dataset.numero;
        if (!reduzir) {
            // Reinicia a animação do CSS: tira a classe, força o navegador
            // a "perceber" (offsetWidth) e coloca de novo.
            numeroRitual.classList.remove('trocou');
            void numeroRitual.offsetWidth;
            numeroRitual.classList.add('trocou');
        }
    }
}


// ---------- 4. Parallax: cada bilhete rola numa velocidade ----------
// data-paralaxe="0.1": anda 10% da distância até o meio da tela.
// Mede o "pai" (a vaga), e não o próprio bilhete: o bilhete se mexe,
// e medir algo que se mexe faria ele "tremer".
const camadas = reduzir ? [] : [...document.querySelectorAll('[data-paralaxe]')];

function moverCamada(el) {
    const caixa = el.parentElement.getBoundingClientRect();
    const distancia = caixa.top + caixa.height / 2 - window.innerHeight / 2;
    // `translate` é separado de `transform`: não briga com o .revelar
    el.style.translate = `0 ${(-distancia * parseFloat(el.dataset.paralaxe)).toFixed(1)}px`;
}


// ---------- 4b. Vitrine: rolar para baixo anda para o lado ----------
// A seção precisa ser alta o bastante para o trilho andar tudo: a altura
// da tela + o quanto o trilho é mais largo que a tela. O CSS usa
// --distancia e --p para mover o trilho (translate).
const vitrine = reduzir ? null : document.querySelector('[data-vitrine]');
const trilho = vitrine && vitrine.querySelector('.vitrine-trilho');
const quadros = vitrine ? [...vitrine.querySelectorAll('.vitrine-quadro')] : [];
const numeroVitrine = vitrine && vitrine.querySelector('[data-vitrine-numero]');
const telaLarga = window.matchMedia('(min-width: 761px)');   // no celular, carrossel comum

function medirVitrine() {
    if (!vitrine) return;
    if (!telaLarga.matches) {
        vitrine.style.height = '';
        vitrine.classList.remove('vitrine-ativa');
        return;
    }
    vitrine.classList.add('vitrine-ativa');
    const distancia = trilho.scrollWidth - window.innerWidth;
    vitrine.style.setProperty('--distancia', `${distancia}px`);
    vitrine.style.height = `${window.innerHeight + distancia}px`;
}

// Qual foto está mais perto do meio da tela: vira o "03 / 06" do canto
function contarVitrine() {
    if (!vitrine || !numeroVitrine) return;
    const meio = window.innerWidth / 2;
    let maisPerto = 0;
    let menorDistancia = Infinity;
    quadros.forEach((quadro, i) => {
        const caixa = quadro.getBoundingClientRect();
        const distancia = Math.abs(caixa.left + caixa.width / 2 - meio);
        if (distancia < menorDistancia) {
            menorDistancia = distancia;
            maisPerto = i;
        }
    });
    numeroVitrine.textContent = String(maisPerto + 1).padStart(2, '0');
}

// Inclinação pela velocidade: rolou rápido, as fotos "deitam" um pouco;
// parou, elas voltam devagar. É o que dá a sensação de peso.
let ultimoY = window.scrollY;
let inclinacao = 0;

function inclinar() {
    const velocidade = window.scrollY - ultimoY;   // pixels por quadro
    ultimoY = window.scrollY;
    // Mistura 15% do valor novo a cada quadro: muda suave, sem tranco
    inclinacao += (Math.max(-8, Math.min(8, velocidade * 0.6)) - inclinacao) * 0.15;
    if (Math.abs(inclinacao) < 0.01) inclinacao = 0;
    if (trilho) trilho.style.setProperty('--inclinacao', `${inclinacao.toFixed(2)}deg`);
    return inclinacao !== 0;   // ainda mexendo? então pede mais um quadro
}


// ---------- 5. Um quadro por vez ----------
// O evento de rolagem dispara dezenas de vezes por segundo. O
// requestAnimationFrame junta tudo e atualiza uma vez por quadro da tela.
let agendado = false;

function atualizar() {
    agendado = false;

    // Barra do topo: quanto da página inteira já foi rolado
    const total = raiz.scrollHeight - window.innerHeight;
    raiz.style.setProperty('--progresso', total > 0 ? (window.scrollY / total).toFixed(4) : 0);

    acenderEtapa();

    if (reduzir) return;
    secoes.forEach((el) => el.style.setProperty('--p', medir(el, el.dataset.rolagem).toFixed(4)));
    paragrafos.forEach(pintarPalavras);
    camadas.forEach(moverCamada);
    contarVitrine();
    if (inclinar()) pedirAtualizacao();
}

function pedirAtualizacao() {
    if (!agendado) {
        agendado = true;
        requestAnimationFrame(atualizar);
    }
}

window.addEventListener('scroll', pedirAtualizacao, { passive: true });
window.addEventListener('resize', () => {
    medirVitrine();
    pedirAtualizacao();
});
// As fotos da vitrine mudam a largura do trilho quando terminam de carregar
window.addEventListener('load', () => {
    medirVitrine();
    pedirAtualizacao();
});
// No celular, o trilho rola sozinho (dedo para o lado): o contador escuta ele também
if (trilho) trilho.addEventListener('scroll', pedirAtualizacao, { passive: true });
medirVitrine();
atualizar();


// ---------- 6. Números que contam até o valor ----------
// Quando o número aparece na tela, ele vai de 0 até o valor em 1,4 s,
// começando rápido e freando no fim (como um contador mecânico).
function contar(el) {
    const alvo = parseInt(el.dataset.alvo, 10);
    const duracao = 1400;
    const inicio = performance.now();

    function quadro(agora) {
        const t = limitar((agora - inicio) / duracao);
        const freando = 1 - Math.pow(1 - t, 3);   // rápido no começo, lento no fim
        el.textContent = Math.round(alvo * freando);
        if (t < 1) requestAnimationFrame(quadro);
    }
    requestAnimationFrame(quadro);
}

const contadores = document.querySelectorAll('[data-contar]');

if (!reduzir && 'IntersectionObserver' in window) {
    const observador = new IntersectionObserver((entradas) => {
        entradas.forEach((entrada) => {
            if (entrada.isIntersecting) {
                contar(entrada.target);
                observador.unobserve(entrada.target);   // conta só uma vez
            }
        });
    }, { threshold: 0.6 });
    contadores.forEach((el) => {
        el.dataset.alvo = el.textContent;   // guarda o valor final...
        el.textContent = '0';               // ...e começa do zero
        observador.observe(el);
    });
}
