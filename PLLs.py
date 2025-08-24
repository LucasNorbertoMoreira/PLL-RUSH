import pygame
import sys
import time
import random
import json

# --- CONFIGURAÇÕES INICIAIS ---

pygame.init()

# --- Lógica para tela ajustável ---
BASE_LARGURA, BASE_ALTURA = 1280, 720
LARGURA_TELA, ALTURA_TELA = BASE_LARGURA, BASE_ALTURA
tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA), pygame.RESIZABLE)
pygame.display.set_caption("PLL Trainer")

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
CINZA_CLARO = (200, 200, 200)
CINZA_ESCURO = (50, 50, 50)
AZUL = (52, 152, 219)
VERMELHO = (231, 76, 60)
AMARELO = (241, 196, 15)
VERDE = (46, 204, 113)

# Fontes (serão definidas na função de escala)
fonte_titulo, fonte_grande, fonte_media, fonte_botao_menu, fonte_pequena, fonte_micro = (None,) * 6
botao_treinar_rect, botao_stats_rect, botao_dnf_rect, botao_voltar_rect, botao_voltar_detalhes_rect, botao_voltar_treino_rect = (None,) * 6


relogio = pygame.time.Clock()

# --- DADOS DO JOGO ---
CASOS_PLL = ["Ua", "Ub", "H", "Z", "Aa", "Ab", "E", "Ja", "Jb", "T", "Ra", "Rb", "F", "Ga", "Gb", "Gc", "Gd", "Na", "Nb", "V", "Y"]

# --- FUNÇÕES AUXILIARES ---

def formatar_tempo(segundos):
    if segundos is None or segundos == float('inf'): return "-.--"
    millis = int((segundos * 100) % 100)
    total_seconds = int(segundos)
    return f"{total_seconds}.{millis:02d}"

def desenhar_texto(texto, fonte, cor, x, y, align="center"):
    text_surf = fonte.render(texto, True, cor)
    text_rect = text_surf.get_rect()
    if align == "center": text_rect.center = (x, y)
    elif align == "topleft": text_rect.topleft = (x, y)
    elif align == "topright": text_rect.topright = (x, y)
    # --- MUDANÇA AQUI: Adicionando novos alinhamentos para precisão vertical ---
    elif align == "midleft": text_rect.midleft = (x, y)
    elif align == "midright": text_rect.midright = (x, y)
    tela.blit(text_surf, text_rect)

def carregar_estatisticas():
    try:
        with open("estatisticas_pll.json", "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {caso: {"tempos": [], "melhor": None} for caso in CASOS_PLL}

def salvar_estatisticas(stats):
    with open("estatisticas_pll.json", "w") as f:
        json.dump(stats, f, indent=4)

def atualizar_elementos_escala(largura, altura):
    global LARGURA_TELA, ALTURA_TELA, tela
    global fonte_titulo, fonte_grande, fonte_media, fonte_botao_menu, fonte_pequena, fonte_micro
    global botao_treinar_rect, botao_stats_rect, botao_dnf_rect, botao_voltar_rect, botao_voltar_detalhes_rect, botao_voltar_treino_rect

    LARGURA_TELA, ALTURA_TELA = largura, altura
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA), pygame.RESIZABLE)
    escala = ALTURA_TELA / BASE_ALTURA

    fonte_titulo = pygame.font.Font(None, int(100 * escala))
    fonte_grande = pygame.font.Font(None, int(150 * escala))
    fonte_media = pygame.font.Font(None, int(75 * escala))
    fonte_botao_menu = pygame.font.Font(None, int(65 * escala))
    fonte_pequena = pygame.font.Font(None, int(50 * escala))
    fonte_micro = pygame.font.Font(None, int(30 * escala))
    
    botao_treinar_rect = pygame.Rect(LARGURA_TELA/2 - 200 * escala, ALTURA_TELA * 0.4, 400 * escala, 100 * escala)
    botao_stats_rect = pygame.Rect(LARGURA_TELA/2 - 200 * escala, ALTURA_TELA * 0.6, 400 * escala, 100 * escala)
    botao_dnf_rect = pygame.Rect(LARGURA_TELA * 0.75, ALTURA_TELA * 0.85, 200 * escala, 80 * escala)
    botao_voltar_rect = pygame.Rect(LARGURA_TELA/2 - 150 * escala, ALTURA_TELA * 0.88, 300 * escala, 80 * escala)
    botao_voltar_detalhes_rect = pygame.Rect(LARGURA_TELA/2 - 150 * escala, ALTURA_TELA * 0.88, 300 * escala, 80 * escala)
    # --- MUDANÇA AQUI: Definindo o retângulo para o novo botão de voltar ---
    botao_voltar_treino_rect = pygame.Rect(LARGURA_TELA * 0.05, ALTURA_TELA * 0.05, 150 * escala, 60 * escala)


# --- INICIALIZAÇÃO DAS VARIÁVEIS ---
atualizar_elementos_escala(LARGURA_TELA, ALTURA_TELA)
estado_jogo = "menu"
estatisticas = carregar_estatisticas()
pll_atual = random.choice(CASOS_PLL)
timer_ativo = False
tempo_inicio = 0
ultimo_tempo = None
tempo_a_confirmar = 0.0
scroll_y = 0
pll_selecionada_stats = None

# --- LOOP PRINCIPAL DO JOGO ---

while True:
    mouse_pos = pygame.mouse.get_pos()
    
    # --- PROCESSAMENTO DE EVENTOS ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            salvar_estatisticas(estatisticas)
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.VIDEORESIZE:
            atualizar_elementos_escala(event.w, event.h)

        if event.type == pygame.MOUSEBUTTONDOWN:
            if estado_jogo in ["estatisticas", "detalhes_estatisticas"]:
                if event.button == 4: scroll_y = min(scroll_y + 40, 0)
                if event.button == 5: scroll_y -= 40

            if event.button == 1:
                if estado_jogo == "menu":
                    if botao_treinar_rect.collidepoint(mouse_pos): estado_jogo = "treinando"
                    if botao_stats_rect.collidepoint(mouse_pos): estado_jogo = "estatisticas"; scroll_y = 0
                elif estado_jogo == "treinando":
                    if botao_dnf_rect.collidepoint(mouse_pos):
                        if timer_ativo: timer_ativo = False
                        ultimo_tempo = "DNF"; pll_atual = random.choice(CASOS_PLL)
                    # --- MUDANÇA AQUI: Lógica de clique para o novo botão de voltar ---
                    if botao_voltar_treino_rect.collidepoint(mouse_pos):
                        if timer_ativo: timer_ativo = False
                        estado_jogo = "menu"
                elif estado_jogo == "confirmando_tempo":
                    if botao_dnf_rect.collidepoint(mouse_pos):
                        ultimo_tempo = "DNF"
                        pll_atual = random.choice(CASOS_PLL)
                        estado_jogo = "treinando"
                elif estado_jogo == "estatisticas":
                    if botao_voltar_rect.collidepoint(mouse_pos):
                        estado_jogo = "menu"
                    else:
                        for i, rect in enumerate(lista_rects_stats):
                            if rect.collidepoint(mouse_pos):
                                pll_selecionada_stats = CASOS_PLL[i]
                                estado_jogo = "detalhes_estatisticas"; scroll_y = 0
                                break
                elif estado_jogo == "detalhes_estatisticas":
                    if botao_voltar_detalhes_rect.collidepoint(mouse_pos):
                        estado_jogo = "estatisticas"; scroll_y = 0
                    else:
                        for i, rect in enumerate(botoes_excluir):
                            if rect.collidepoint(mouse_pos):
                                estatisticas[pll_selecionada_stats]["tempos"].pop(i)
                                tempos_restantes = estatisticas[pll_selecionada_stats]["tempos"]
                                estatisticas[pll_selecionada_stats]["melhor"] = min(tempos_restantes) if tempos_restantes else None
                                break

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if estado_jogo == "treinando":
                    if not timer_ativo:
                        timer_ativo = True; tempo_inicio = time.time()
                    else:
                        timer_ativo = False
                        tempo_a_confirmar = time.time() - tempo_inicio
                        estado_jogo = "confirmando_tempo"
                elif estado_jogo == "confirmando_tempo":
                    ultimo_tempo = tempo_a_confirmar
                    estatisticas[pll_atual]["tempos"].append(ultimo_tempo)
                    melhor_anterior = estatisticas[pll_atual]["melhor"]
                    if melhor_anterior is None or ultimo_tempo < melhor_anterior:
                        estatisticas[pll_atual]["melhor"] = ultimo_tempo
                    pll_atual = random.choice(CASOS_PLL)
                    estado_jogo = "treinando"

    # --- DESENHO NA TELA ---
    tela.fill(CINZA_ESCURO)

    lista_rects_stats = []
    botoes_excluir = []

    if estado_jogo == "menu":
        desenhar_texto("PLL Trainer", fonte_titulo, BRANCO, LARGURA_TELA / 2, ALTURA_TELA * 0.2)
        pygame.draw.rect(tela, AZUL, botao_treinar_rect, border_radius=15)
        desenhar_texto("Começar a Treinar", fonte_botao_menu, BRANCO, botao_treinar_rect.centerx, botao_treinar_rect.centery)
        pygame.draw.rect(tela, CINZA_CLARO, botao_stats_rect, border_radius=15)
        desenhar_texto("Ver Estatísticas", fonte_botao_menu, PRETO, botao_stats_rect.centerx, botao_stats_rect.centery)

    elif estado_jogo == "treinando" or estado_jogo == "confirmando_tempo":
        desenhar_texto(f"Permutação {pll_atual}", fonte_media, BRANCO, LARGURA_TELA / 2, ALTURA_TELA * 0.15)
        placeholder_imagem_rect = pygame.Rect(LARGURA_TELA/2 - 150, ALTURA_TELA * 0.25, 300, 300)
        pygame.draw.rect(tela, PRETO, placeholder_imagem_rect)
        desenhar_texto("?", fonte_grande, BRANCO, placeholder_imagem_rect.centerx, placeholder_imagem_rect.centery)
        tempo_display = time.time() - tempo_inicio if timer_ativo else (tempo_a_confirmar if estado_jogo == "confirmando_tempo" else 0.0)
        desenhar_texto(formatar_tempo(tempo_display), fonte_grande, BRANCO, LARGURA_TELA / 2, ALTURA_TELA * 0.7)
        tempos_do_caso = estatisticas[pll_atual]["tempos"]
        ultimo_tempo_caso = tempos_do_caso[-1] if tempos_do_caso else None
        desenhar_texto(f"Último para {pll_atual}: {formatar_tempo(ultimo_tempo_caso)}", fonte_pequena, CINZA_CLARO, LARGURA_TELA * 0.05, ALTURA_TELA * 0.9, align="topleft")
        pygame.draw.rect(tela, VERMELHO, botao_dnf_rect, border_radius=10)
        desenhar_texto("DNF", fonte_media, BRANCO, botao_dnf_rect.centerx, botao_dnf_rect.centery)
        
        # --- MUDANÇA AQUI: Desenhando o novo botão de voltar ---
        pygame.draw.rect(tela, CINZA_CLARO, botao_voltar_treino_rect, border_radius=10)
        desenhar_texto("Menu", fonte_pequena, PRETO, botao_voltar_treino_rect.centerx, botao_voltar_treino_rect.centery)

        if estado_jogo == "confirmando_tempo":
            desenhar_texto("ESPAÇO para Salvar | Clique em DNF para Anular", fonte_pequena, AMARELO, LARGURA_TELA/2, ALTURA_TELA * 0.8)

    elif estado_jogo == "estatisticas":
        desenhar_texto("Estatísticas por Caso", fonte_titulo, BRANCO, LARGURA_TELA / 2, ALTURA_TELA * 0.1)
        
        pos_y_inicial = ALTURA_TELA * 0.25
        altura_item = 60
        altura_total_lista = len(CASOS_PLL) * altura_item
        max_scroll = max(0, altura_total_lista - (ALTURA_TELA * 0.6))
        scroll_y = max(-max_scroll, min(0, scroll_y))

        for i, caso in enumerate(CASOS_PLL):
            pos_y = pos_y_inicial + i * altura_item + scroll_y
            rect = pygame.Rect(LARGURA_TELA * 0.2, pos_y, LARGURA_TELA * 0.6, 50)
            lista_rects_stats.append(rect)
            if pos_y > ALTURA_TELA * 0.15 and pos_y < ALTURA_TELA * 0.85:
                cor_fundo = (70, 70, 70) if rect.collidepoint(mouse_pos) else CINZA_ESCURO
                pygame.draw.rect(tela, cor_fundo, rect, border_radius=5)
                melhor_tempo_caso = estatisticas[caso]["melhor"]
                num_solves = len(estatisticas[caso]["tempos"])
                # --- MUDANÇA AQUI: Usando o novo alinhamento 'midleft' e 'midright' ---
                desenhar_texto(f"{caso}", fonte_pequena, BRANCO, rect.left + 50, rect.centery, align="midleft")
                desenhar_texto(f"Soluções: {num_solves}", fonte_pequena, CINZA_CLARO, rect.centerx, rect.centery)
                desenhar_texto(f"Melhor: {formatar_tempo(melhor_tempo_caso)}", fonte_pequena, AMARELO, rect.right - 50, rect.centery, align="midright")

        pygame.draw.rect(tela, CINZA_CLARO, botao_voltar_rect, border_radius=10)
        desenhar_texto("Voltar", fonte_media, PRETO, botao_voltar_rect.centerx, botao_voltar_rect.centery)

    elif estado_jogo == "detalhes_estatisticas":
        desenhar_texto(f"Tempos - Permutação {pll_selecionada_stats}", fonte_media, BRANCO, LARGURA_TELA / 2, ALTURA_TELA * 0.1)
        
        tempos = estatisticas[pll_selecionada_stats]["tempos"]
        if not tempos:
            desenhar_texto("Nenhum tempo registado.", fonte_pequena, CINZA_CLARO, LARGURA_TELA / 2, ALTURA_TELA / 2)
        else:
            pos_y_inicial = ALTURA_TELA * 0.2
            altura_item = 45
            altura_total_lista = len(tempos) * altura_item
            max_scroll = max(0, altura_total_lista - (ALTURA_TELA * 0.65))
            scroll_y = max(-max_scroll, min(0, scroll_y))
            for i, tempo in enumerate(tempos):
                pos_y = pos_y_inicial + i * altura_item + scroll_y
                if pos_y > ALTURA_TELA * 0.15 and pos_y < ALTURA_TELA * 0.85:
                    desenhar_texto(f"{i+1}. {formatar_tempo(tempo)}", fonte_pequena, BRANCO, LARGURA_TELA / 2 - 50, pos_y, align="topright")
                    delete_rect = pygame.Rect(LARGURA_TELA / 2 + 70, pos_y - 20, 40, 40)
                    botoes_excluir.append(delete_rect)
                    cor_botao = (255, 100, 100) if delete_rect.collidepoint(mouse_pos) else VERMELHO
                    pygame.draw.rect(tela, cor_botao, delete_rect, border_radius=5)
                    desenhar_texto("X", fonte_micro, BRANCO, delete_rect.centerx, delete_rect.centery)
                else:
                    botoes_excluir.append(pygame.Rect(-1000, -1000, 0, 0))
        pygame.draw.rect(tela, CINZA_CLARO, botao_voltar_detalhes_rect, border_radius=10)
        desenhar_texto("Voltar", fonte_media, PRETO, botao_voltar_detalhes_rect.centerx, botao_voltar_detalhes_rect.centery)


    # --- ATUALIZAÇÃO FINAL ---
    pygame.display.flip()
    relogio.tick(60)
