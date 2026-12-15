// Efeitos de todas as páginas.

// 1. "Aparecer ao rolar": elementos com a classe .revelar começam escondidos
//    (pelo CSS) e ganham .visivel quando entram na tela.
//    O IntersectionObserver é o navegador avisando "esse elemento apareceu",
//    bem mais leve do que checar a posição a cada rolagem.
const revelar = document.querySelectorAll('.revelar');

if ('IntersectionObserver' in window) {
    const observador = new IntersectionObserver((entradas) => {
        entradas.forEach((entrada) => {
            if (entrada.isIntersecting) {
                entrada.target.classList.add('visivel');
                observador.unobserve(entrada.target);  // anima só uma vez
            }
        });
    }, {
        threshold: 0.15,                 // 15% do elemento visível
        rootMargin: '0px 0px -40px 0px', // espera ele subir um pouquinho
    });
    revelar.forEach((el) => observador.observe(el));
} else {
    // Navegador muito antigo: mostra tudo de uma vez
    revelar.forEach((el) => el.classList.add('visivel'));
}

// 2. Botão flutuante de WhatsApp: aparece depois de rolar 400px
//    (no topo da página o botão "Agendar" já está à vista).
const whatsapp = document.querySelector('.whatsapp-flutuante');

if (whatsapp) {
    const atualizar = () => whatsapp.classList.toggle('visivel', window.scrollY > 400);
    window.addEventListener('scroll', atualizar, { passive: true });
    atualizar();
}
