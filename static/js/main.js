// 页面加载完成后执行
window.addEventListener('DOMContentLoaded', function() {
    // 添加像素风格的背景动画
    createPixelParticles();
    
    // 处理回复按钮点击事件
    handleReplyButtons();
    
    // 为导航栏添加滚动效果
    addNavbarScrollEffect();
    
    // 为内容卡片添加悬停动画
    addCardHoverEffects();
});

// 创建像素风格的粒子效果
function createPixelParticles() {
    // 检查是否已存在动画容器
    let animationContainer = document.querySelector('.pixel-animation');
    if (!animationContainer) {
        animationContainer = document.createElement('div');
        animationContainer.className = 'pixel-animation';
        document.body.appendChild(animationContainer);
    }
    
    // 创建随机像素点
    const particleCount = 50;
    for (let i = 0; i < particleCount; i++) {
        createRandomParticle();
    }
}

// 创建随机像素粒子
function createRandomParticle() {
    const particle = document.createElement('div');
    
    // 随机大小、位置和颜色
    const size = Math.random() * 4 + 2;
    const x = Math.random() * 100;
    const y = Math.random() * 100;
    const duration = Math.random() * 10 + 10;
    const delay = Math.random() * 5;
    
    // 设置粒子样式
    particle.style.position = 'fixed';
    particle.style.width = size + 'px';
    particle.style.height = size + 'px';
    particle.style.backgroundColor = '#4a6fa5';
    particle.style.left = x + 'vw';
    particle.style.top = y + 'vh';
    particle.style.opacity = '0.3';
    particle.style.zIndex = '-1';
    
    // 添加动画
    particle.style.animation = `pixel-float ${duration}s ease-in-out ${delay}s infinite`;
    
    document.body.appendChild(particle);
    
    // 动画结束后移除粒子并创建新的
    setTimeout(() => {
        document.body.removeChild(particle);
        createRandomParticle();
    }, (duration + delay) * 1000);
}

// 处理回复按钮点击事件
function handleReplyButtons() {
    const replyButtons = document.querySelectorAll('.btn-reply');
    replyButtons.forEach(button => {
        button.addEventListener('click', function() {
            const commentId = this.getAttribute('data-comment-id') || this.id.split('-').pop();
            const replyForm = document.getElementById(`reply-form-${commentId}`);
            
            if (replyForm) {
                replyForm.classList.toggle('hidden');
                // 如果显示表单，自动聚焦到文本框
                if (!replyForm.classList.contains('hidden')) {
                    const textarea = replyForm.querySelector('textarea');
                    if (textarea) {
                        textarea.focus();
                    }
                }
            }
        });
    });
}

// 为导航栏添加滚动效果
function addNavbarScrollEffect() {
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 50) {
                navbar.style.backgroundColor = '#3a5a85';
                navbar.style.padding = '10px 0';
            } else {
                navbar.style.backgroundColor = '#4a6fa5';
                navbar.style.padding = '15px 0';
            }
        });
    }
}

// 为内容卡片添加悬停动画
function addCardHoverEffects() {
    const cards = document.querySelectorAll('.content-card');
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
            this.style.boxShadow = '6px 6px 0 #333';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
            this.style.boxShadow = '4px 4px 0 #333';
        });
    });
}

// 添加音频可视化效果
function addAudioVisualization() {
    const audioElements = document.querySelectorAll('audio');
    audioElements.forEach(audio => {
        audio.addEventListener('play', function() {
            // 创建音频上下文
            const audioContext = new (window.AudioContext || window.webkitAudioContext)();
            const source = audioContext.createMediaElementSource(this);
            const analyser = audioContext.createAnalyser();
            
            // 连接音频节点
            source.connect(analyser);
            analyser.connect(audioContext.destination);
            
            // 设置分析器参数
            analyser.fftSize = 256;
            const bufferLength = analyser.frequencyBinCount;
            const dataArray = new Uint8Array(bufferLength);
            
            // 创建可视化元素
            const canvas = document.createElement('canvas');
            canvas.className = 'audio-visualizer';
            canvas.width = 300;
            canvas.height = 60;
            
            // 找到音频元素的父元素并添加可视化
            const parent = this.parentNode;
            parent.appendChild(canvas);
            
            const ctx = canvas.getContext('2d');
            
            // 动画循环
            function draw() {
                requestAnimationFrame(draw);
                analyser.getByteFrequencyData(dataArray);
                
                ctx.clearRect(0, 0, canvas.width, canvas.height);
                ctx.fillStyle = '#4a6fa5';
                
                const barWidth = (canvas.width / bufferLength) * 2.5;
                let x = 0;
                
                // 绘制像素风格的音频可视化
                for (let i = 0; i < bufferLength; i++) {
                    // 像素风格效果 - 只绘制整数高度
                    const barHeight = Math.floor(dataArray[i] / 10) * 10;
                    
                    if (barHeight > 0) {
                        ctx.fillRect(x, canvas.height - barHeight, barWidth, barHeight);
                    }
                    
                    x += barWidth + 1;
                }
            }
            
            draw();
            
            // 音频停止时清理
            this.addEventListener('ended', function() {
                parent.removeChild(canvas);
                audioContext.close();
            });
        });
    });
}

// 为页面添加键盘快捷键
function addKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl+Enter 提交表单
        if (e.ctrlKey && e.key === 'Enter') {
            const activeForm = document.querySelector('form:focus-within');
            if (activeForm) {
                const submitButton = activeForm.querySelector('[type="submit"]');
                if (submitButton) {
                    submitButton.click();
                }
            }
        }
        
        // Esc 键隐藏所有回复表单
        if (e.key === 'Escape') {
            const replyForms = document.querySelectorAll('.reply-form:not(.hidden)');
            replyForms.forEach(form => {
                form.classList.add('hidden');
            });
        }
    });
}

// 创建动态像素装饰
function createDynamicPixelDecorations() {
    const decorations = [
        { type: 'music-note', x: '10%', y: '20%' },
        { type: 'music-note', x: '90%', y: '30%' },
        { type: 'headphones', x: '5%', y: '70%' },
        { type: 'piano', x: '85%', y: '80%' }
    ];
    
    decorations.forEach(decoration => {
        const element = document.createElement('div');
        element.className = `pixel-decoration pixel-${decoration.type}`;
        element.style.position = 'fixed';
        element.style.left = decoration.x;
        element.style.top = decoration.y;
        element.style.width = '40px';
        element.style.height = '40px';
        element.style.opacity = '0.5';
        element.style.zIndex = '-1';
        element.style.animation = `pixel-float 8s ease-in-out ${Math.random() * 5}s infinite`;
        
        // 设置背景图片
        if (decoration.type === 'music-note') {
            element.style.backgroundImage = "url('data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22 fill=%22%234a6fa5%22%3E%3Cpath d=%22M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3M8 19.98c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2z%22/%3E%3C/svg%3E')";
        } else if (decoration.type === 'headphones') {
            element.style.backgroundImage = "url('data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22 fill=%22%234a6fa5%22%3E%3Cpath d=%22M3 18v-6c0-3.31 2.69-6 6-6s6 2.69 6 6v6M5 12v4h2v-4M17 16v-4h2v4M19 12c0 4.42-3.58 8-8 8s-8-3.58-8-8 3.58-8 8-8 8 3.58 8 8z%22/%3E%3C/svg%3E')";
        } else if (decoration.type === 'piano') {
            element.style.backgroundImage = "url('data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22 fill=%22%234a6fa5%22%3E%3Cpath d=%22M21 3H3c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h18c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2m0 16H3V5h18v14M5 10h14M5 14h14%22/%3E%3C/svg%3E')";
        }
        
        element.style.backgroundSize = 'contain';
        element.style.backgroundRepeat = 'no-repeat';
        element.style.backgroundPosition = 'center';
        
        document.body.appendChild(element);
    });
}

// 添加自定义CSS动画
function addCustomAnimations() {
    const style = document.createElement('style');
    style.textContent = `
        @keyframes pixel-float {
            0%, 100% {
                transform: translateY(0) rotate(0deg);
            }
            25% {
                transform: translateY(-10px) rotate(5deg);
            }
            50% {
                transform: translateY(0) rotate(0deg);
            }
            75% {
                transform: translateY(10px) rotate(-5deg);
            }
        }
        
        @keyframes pixel-pulse {
            0%, 100% {
                transform: scale(1);
            }
            50% {
                transform: scale(1.05);
            }
        }
        
        .pixel-button:hover {
            animation: pixel-pulse 0.3s ease-in-out;
        }
    `;
    document.head.appendChild(style);
}

// 初始化所有功能
function initAllFeatures() {
    createPixelParticles();
    handleReplyButtons();
    addNavbarScrollEffect();
    addCardHoverEffects();
    addAudioVisualization();
    addKeyboardShortcuts();
    createDynamicPixelDecorations();
    addCustomAnimations();
}

// 延迟初始化以确保页面完全加载
setTimeout(initAllFeatures, 500);