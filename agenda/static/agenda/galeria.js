// Galeria da página inicial: troca a foto sozinha e abre o modal no clique.
// Sem bibliotecas: só JavaScript do navegador e o elemento <dialog>.

const galeria = document.querySelector('[data-galeria]');

if (galeria) {
    const fotos = [...galeria.querySelectorAll('.galeria-foto')];
    const pontos = [...galeria.querySelectorAll('.galeria-pontos button')];
    const legendaAtual = galeria.querySelector('[data-legenda-atual]');
    const TEMPO = 4500;  // milissegundos entre uma foto e outra

    // Quem pediu ao sistema "menos animação" não recebe troca automática.
    const semAnimacao = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    let atual = 0;
    let relogio = null;

    // Mostra a foto de número i (dá a volta: depois da última vem a primeira)
    function mostrar(i) {
        atual = (i + fotos.length) % fotos.length;
        fotos.forEach((foto, k) => foto.classList.toggle('ativa', k === atual));
        pontos.forEach((ponto, k) => ponto.setAttribute('aria-current', k === atual ? 'true' : 'false'));
        legendaAtual.textContent = fotos[atual].dataset.legenda;
    }

    function tocar() {
        parar();
        // Com o modal aberto a galeria fica parada (o mouse "sai" dela ao abrir o modal)
        if (!semAnimacao && !modal.open) {
            relogio = setInterval(() => mostrar(atual + 1), TEMPO);
        }
    }

    function parar() {
        clearInterval(relogio);
    }

    // Pausa enquanto o mouse está em cima, para dar tempo de olhar
    galeria.addEventListener('mouseenter', parar);
    galeria.addEventListener('mouseleave', tocar);

    pontos.forEach((ponto, k) => {
        ponto.addEventListener('click', () => {
            mostrar(k);
            tocar();
        });
    });

    // ---------- Modal ----------
    const modal = document.getElementById('modal-galeria');
    const modalImg = modal.querySelector('[data-modal-img]');
    const modalLegenda = modal.querySelector('[data-modal-legenda]');
    const modalContador = modal.querySelector('[data-modal-contador]');
    const modalAutor = modal.querySelector('[data-modal-autor]');
    const modalLicenca = modal.querySelector('[data-modal-licenca]');

    let noModal = 0;

    // Copia a foto, a legenda e o crédito da foto i para dentro do modal
    function preencherModal(i) {
        noModal = (i + fotos.length) % fotos.length;
        const foto = fotos[noModal];
        const img = foto.querySelector('img');
        modalImg.src = img.src;
        modalImg.alt = img.alt;
        modalLegenda.textContent = foto.dataset.legenda;
        modalContador.textContent = `${noModal + 1} de ${fotos.length}`;
        modalAutor.textContent = foto.dataset.autor;
        modalAutor.href = foto.dataset.origem;
        modalLicenca.textContent = foto.dataset.licenca;
        modalLicenca.href = foto.dataset.licencaLink;  // data-licenca-link vira licencaLink
    }

    fotos.forEach((foto, k) => {
        foto.addEventListener('click', () => {
            parar();
            preencherModal(k);
            modal.showModal();  // showModal(): abre como modal (fundo escurecido, Esc fecha)
        });
    });

    modal.querySelector('[data-fechar]').addEventListener('click', () => modal.close());
    modal.querySelector('[data-anterior]').addEventListener('click', () => preencherModal(noModal - 1));
    modal.querySelector('[data-proxima]').addEventListener('click', () => preencherModal(noModal + 1));

    // Setas do teclado passam as fotos (Esc o próprio <dialog> já trata)
    modal.addEventListener('keydown', (evento) => {
        if (evento.key === 'ArrowLeft') preencherModal(noModal - 1);
        if (evento.key === 'ArrowRight') preencherModal(noModal + 1);
    });

    // Clicar no fundo escuro fecha. O clique no fundo "acerta" o próprio <dialog>,
    // porque todo o conteúdo fica dentro de .modal-conteudo.
    modal.addEventListener('click', (evento) => {
        if (evento.target === modal) modal.close();
    });

    // Ao fechar, a galeria continua da foto que estava aberta no modal
    modal.addEventListener('close', () => {
        mostrar(noModal);
        tocar();
    });

    tocar();
}
