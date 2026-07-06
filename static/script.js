gsap.registerPlugin(ScrollTrigger);

var tl = gsap.timeline();

tl.from("#loader-text-container h1", {
    y: 50, opacity: 0, duration: 1, ease: "power3.out"
})
.from("#loader-text-container h5", {
    y: 30, opacity: 0, duration: 1, delay: 0.2
}, "-=0.5")

.to("#loader-text-container", {
    scale: 3,          
    opacity: 0,         
    duration: 1.5,     
    ease: "power2.inOut",
    delay: 0.5
})

.to("#shutter-top", {
    y: "-100%",        
    duration: 1.2,
    ease: "power4.inOut"
}, "-=1")              

.to("#shutter-bottom", {
    y: "100%",         
    duration: 1.2,
    ease: "power4.inOut"
}, "<")                 

.to("#main-wrapper", {
    opacity: 1,
    scale: 1,          
    duration: 1.5,
    ease: "power2.out"
}, "-=1");


document.addEventListener("mousemove", (e) => {
    const shapes = document.querySelectorAll(".shape");
    const x = (window.innerWidth - e.pageX * 2) / 100;
    const y = (window.innerHeight - e.pageY * 2) / 100;

    shapes.forEach(shape => {
        const speed = shape.getAttribute("data-speed");
        const xPos = x * speed;
        const yPos = y * speed;
        
        gsap.to(shape, {
            x: xPos,
            y: yPos,
            duration: 1,
            ease: "power1.out"
        });
    });
});


gsap.utils.toArray(".gs-reveal").forEach(function(elem) {
    gsap.from(elem, {
        scrollTrigger: {
            trigger: elem,
            start: "top 85%", 
            toggleActions: "play none none reverse"
        },
        y: 50,
        opacity: 0,
        duration: 1,
        ease: "power3.out"
    });
});

gsap.from(".hero-title", {
    scrollTrigger: "#hero",
    y: 50,
    opacity: 0,
    duration: 1.2,
    delay: 2.5, 
    ease: "power3.out"
});