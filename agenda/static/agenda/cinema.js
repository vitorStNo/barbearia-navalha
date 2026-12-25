// Efeitos "de cinema" da página inicial: abertura, títulos letra por letra,
// cursor próprio, botões magnéticos e a porta "A cadeira é sua".
//
// Como no rolagem.js: quem pediu "menos movimento" no sistema não recebe nada
// disso, e a página funciona igual sem este arquivo.

const reduzir = window.matchMedia('(prefers-reduced-motion: reduce)').matches;


// ---------- 1. Abertura: o contador de 00 a 100 ----------
// O resto da abertura (navalha, corte, cortinas) é só CSS. Aqui só o número.
const numeroAbertura = document.querySelector('[data-abertura-numero]');

if (document.documentElement.classList.contains('abrindo') && numeroAbertura) {
    const inicio = performance.now();
    const duracao = 1000;
    const quadro = (agora) => {
        const t = Math.min(1, (agora - inicio) / duracao);
        const freando = 1 - Math.pow(1 - t, 3);
        numeroAbertura.textContent = String(Math.round(freando * 100)).padStart(2, '0');
        if (t < 1) requestAnimationFrame(quadro);
    };
    requestAnimationFrame(quadro);

    // Quando a abertura termina, tira a classe (o CSS não precisa mais dela)
    document.querySelector('.abertura').addEventListener('animationend', (evento) => {
        if (evento.animationName === 'abertura-sumir') {
            document.documentElement.classList.remove('abrindo');
        }
    });
}


// ---------- 2. Títulos: cada letra sobe de trás de uma máscara ----------
// Troca o texto do título por <span class="letra">. Cada PALAVRA fica num
// <span class="palavra-mascara"> (overflow: hidden), que esconde a letra
// enquanto ela está "embaixo". --l é a posição da letra: dá o atraso.
// O leitor de tela continua lendo o título inteiro (aria-label).
function quebrarEmLetras(titulo) {
    titulo.setAttribute('aria-label', titulo.textContent.replace(/\s+/g, ' ').trim());
    let posicao = 0;
    const nos = [...titulo.childNodes];
    titulo.textContent = '';

    nos.forEach((no) => {
        if (no.nodeType !== Node.TEXT_NODE) {
            titulo.append(no);   // ex.: o <br> do "O ritual<br>da casa"
            return;
        }
        no.textContent.split(/(\s+)/).forEach((pedaco) => {
            if (!pedaco) return;
            if (/^\s+$/.test(pedaco)) {
                titulo.append(' ');
                return;
            }
            const palavra = document.createElement('span');
            palavra.className = 'palavra-mascara';
            palavra.setAttribute('aria-hidden', 'true');
            [...pedaco].forEach((letra) => {
                const span = document.createElement('span');
                span.className = 'letra';
                span.textContent = letra;
                span.style.setProperty('--l', posicao++);
                palavra.append(span);
            });
            titulo.append(palavra);
        });
    });
}

if (!reduzir && 'IntersectionObserver' in window) {
    // Todos os títulos de seção, menos o do destaque (que já tem a própria entrada)
    const titulos = document.querySelectorAll('main h2:not(.destaque h2)');
    const observador = new IntersectionObserver((entradas) => {
        entradas.forEach((entrada) => {
            if (entrada.isIntersecting) {
                entrada.target.classList.add('letras-visiveis');
                observador.unobserve(entrada.target);
            }
        });
    }, { threshold: 0.5 });

    titulos.forEach((titulo) => {
        quebrarEmLetras(titulo);
        titulo.classList.add('letras');
        observador.observe(titulo);
    });
}


// ---------- 3. Cursor próprio ----------
// Só em computador (mouse: pointer fine). Uma bolinha que segue o mouse com
// um pequeno atraso. Sobre links e botões ela cresce e mostra um texto
// (data-cursor, ou "Abrir" por padrão).
const temMouse = window.matchMedia('(pointer: fine)').matches;

if (!reduzir && temMouse) {
    const cursor = document.createElement('div');
    cursor.className = 'cursor';
    cursor.setAttribute('aria-hidden', 'true');
    cursor.innerHTML = '<span class="cursor-texto"></span>';
    document.body.append(cursor);
    document.documentElement.classList.add('cursor-ativo');

    const texto = cursor.querySelector('.cursor-texto');
    let mouseX = -100, mouseY = -100;   // onde o mouse está
    let x = -100, y = -100;             // onde a bolinha está (vai atrás)

    window.addEventListener('mousemove', (evento) => {
        mouseX = evento.clientX;
        mouseY = evento.clientY;
        cursor.classList.add('visivel');
    }, { passive: true });

    document.addEventListener('mouseleave', () => cursor.classList.remove('visivel'));

    // A cada quadro, a bolinha anda 20% do caminho até o mouse:
    // rápido quando longe, devagar quando perto (parece ter "peso")
    const seguir = () => {
        x += (mouseX - x) * 0.2;
        y += (mouseY - y) * 0.2;
        cursor.style.translate = `${x.toFixed(1)}px ${y.toFixed(1)}px`;
        requestAnimationFrame(seguir);
    };
    requestAnimationFrame(seguir);

    // Passou por cima de algo clicável? A bolinha cresce.
    const clicavel = 'a, button, summary, label, [data-cursor]';
    document.addEventListener('mouseover', (evento) => {
        const alvo = evento.target.closest(clicavel);
        cursor.classList.toggle('sobre', Boolean(alvo));
        texto.textContent = alvo ? (alvo.dataset.cursor || '') : '';
        cursor.classList.toggle('com-texto', Boolean(alvo && alvo.dataset.cursor));
    });

    // Clique: a bolinha "aperta"
    window.addEventListener('mousedown', () => cursor.classList.add('apertado'));
    window.addEventListener('mouseup', () => cursor.classList.remove('apertado'));
}


// ---------- 4. Botões magnéticos ----------
// Quando o mouse chega perto, o botão anda um pouco na direção dele.
// Usa `translate` (e não transform) para não brigar com o hover do botão.
if (!reduzir && temMouse) {
    document.querySelectorAll('[data-magnetico]').forEach((botao) => {
        botao.addEventListener('mousemove', (evento) => {
            const caixa = botao.getBoundingClientRect();
            const dx = evento.clientX - (caixa.left + caixa.width / 2);
            const dy = evento.clientY - (caixa.top + caixa.height / 2);
            botao.style.translate = `${(dx * 0.35).toFixed(1)}px ${(dy * 0.45).toFixed(1)}px`;
        });
        botao.addEventListener('mouseleave', () => {
            botao.style.translate = '';
        });
    });
}


// ---------- 5. A porta "A cadeira é sua" ----------
// A porta começa fechada e, quando pelo menos 40% da seção aparece na tela
// (na primeira rolada), abre sozinha. Quem anima é o CSS (--abertura);
// aqui só trocamos a classe. Abre uma vez só: depois disso, fica aberta.
// Sem este script (ou com "menos movimento"), a foto já aparece aberta.
const mergulho = document.querySelector('[data-porta]');

if (mergulho && !reduzir && 'IntersectionObserver' in window) {
    mergulho.classList.add('porta-fechada');
    const observadorPorta = new IntersectionObserver((entradas) => {
        if (entradas[0].isIntersecting) {
            mergulho.classList.replace('porta-fechada', 'porta-aberta');
            observadorPorta.disconnect();
        }
    }, { threshold: 0.4 });
    observadorPorta.observe(mergulho);
}
