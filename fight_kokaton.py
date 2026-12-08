import os
import random
import sys
import time
import pygame as pg
import math


WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
NUM_OF_BOMBS = 5 # 練習問題5
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    delta = {  # 押下キーと移動量の辞書
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False)  # デフォルトのこうかとん（右向き）
    imgs = {  # 0度から反時計回りに定義
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数 xy：こうかとん画像の初期位置座標タプル
        """
        self.img = __class__.imgs[(+5, 0)]
        self.rct: pg.Rect = self.img.get_rect()
        self.rct.center = xy
        self.dire = (+5, 0)

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとん画像を切り替え，画面に転送する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 screen：画面Surface
        """
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        sum_mv = [0, 0]
        if sum_mv != [0, 0]:
            self.dire = sum_mv
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
        if sum_mv != [0, 0]:
            self.dire = tuple(sum_mv)
            self.img = __class__.imgs[self.dire]
        screen.blit(self.img, self.rct)


class Beam: # 練習問題1:Beamクラス実装
    """
    こうかとんが放つビームに関するクラス
    """
    def __init__(self, bird:"Bird"):
        """
        ビーム画像Surfaceを生成する
        引数 bird：ビームを放つこうかとん（Birdインスタンス）
        """
        self.vx, self.vy = bird.dire
        self.img = pg.image.load(f"fig/beam.png")
        rad = math.atan2(-self.vy, self.vx)
        angle = math.degrees(rad)
        self.img = pg.transform.rotozoom(self.img, angle, 1.0)

        self.rct = self.img.get_rect()
        self.rct.centerx = bird.rct.centerx + bird.rct.width * self.vx / 5
        self.rct.centery = bird.rct.centery + bird.rct.height * self.vy / 5

        # self.rct = self.img.get_rect()
        # self.rct.centery = bird.rct.centery
        # self.rct.left = bird.rct.right
        # self.vx, self.vy = +5, 0

    def update(self, screen: pg.Surface):
        """
        ビームを速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        if check_bound(self.rct) == (True, True):
            self.rct.move_ip(self.vx, self.vy)
            if check_bound(self.rct) == (True, True):
                screen.blit(self.img, self.rct)
                return True

        return False    


class Bomb:
    """
    爆弾に関するクラス
    """
    def __init__(self, color: tuple[int, int, int], rad: int):
        """
        引数に基づき爆弾円Surfaceを生成する
        引数1 color：爆弾円の色タプル
        引数2 rad：爆弾円の半径
        """
        self.img = pg.Surface((2*rad, 2*rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)


class Explosion:
    """
    爆発エフェクトに関するクラス
    """
    def __init__(self, bomb: "Bomb"):
        img = pg.image.load("fig/explosion.gif").convert_alpha() # 演習3 爆発画像と上下左右反転した画像
        self.imgs = [
            img,
            pg.transform.flip(img, True, True)
        ]

        self.rct = self.imgs[0].get_rect() # 演習3 爆発画像の表示位置を爆弾の中心に合わせる
        self.rct.center = bomb.rct.center
        self.life = 10

    def update(self, screen: pg.Surface):
        self.life -= 1

        if self.life > 0:
            img = self.imgs[self.life % 2]
            screen.blit(img, self.rct)


class Score:
    """
    スコア表示に関するクラス
    """
    def __init__(self):
        self.fonto = pg.font.Font(None, 50)
        self.color = (0, 0, 255)
        self.score = 0

        self.img = self.fonto.render("Score: 0", 0, self.color)
        self.rct = self.img.get_rect()
        self.rct.center = (100, HEIGHT - 50)

    def update(self, screen: pg.Surface):
        """
        現在のスコアを表示する
        引数 screen：画面Surface
        """
        self.img = self.fonto.render(f"Score: {self.score}", 0, self.color)
        self.rct = self.img.get_rect()
        self.rct.center = (100, HEIGHT - 50)

        screen.blit(self.img, self.rct)


def main():
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))    
    bg_img = pg.image.load("fig/pg_bg.jpg")
    bird = Bird((300, 200))
    # bomb = Bomb((255, 0, 0), 10)
    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)] # 練習問題5
    # beams = None  # ゲーム初期化時にはビームは存在しない 練習問題1
    beams = [] # ビームのための空のリスト 演習2
    explosions = []  # 演習3 爆発エフェクト
    score = Score() # 演習1
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE: # 練習問題1
                # スペースキー押下でBeamクラスのインスタンス生成
                beams.append(Beam(bird)) # ビームをリストに追加 演習2
        screen.blit(bg_img, [0, 0])

        for bomb in bombs: # 練習問題5 練習問題2
            if bomb != None:
                if bird.rct.colliderect(bomb.rct):
                    # ゲームオーバー時に，こうかとん画像を切り替え，1秒間表示させる
                    bird.change_img(8, screen)
                    fonto = pg.font.Font(None, 80) # ゲームオーバー画面 練習4
                    txt = fonto.render("Game Over", True, (255, 0, 0))
                    screen.blit(txt, [WIDTH//2-150, HEIGHT//2])
                    pg.display.update()
                    time.sleep(5)
                    time.sleep(1)
                    return

        for explosion in explosions: # 演習3
                    explosion.update(screen)

        for j, beam in enumerate(beams): # 演習2
                    if beam is not None:
                        for i, bomb in enumerate(bombs):
                            if bomb is not None:
                                if beam.rct.colliderect(bomb.rct):
                                    explosions.append(Explosion(bomb)) # 演習3 エフェクト
                                    bombs[i] = None
                                    beams[j] = None
                                    bird.change_img(6, screen)
                                    score.score += 1
                                    pg.display.update()
                                    break

        

        bombs = [bomb for bomb in bombs if bomb is not None]
        beams = [beam for beam in beams if beam is not None]
        explosions = [explosion for explosion in explosions if explosion.life > 0]

        key_lst = pg.key.get_pressed()
        bird.update(key_lst, screen)
        # if beam is not None:
        #     beam.update(screen) # 練習問題1
        for bomb in bombs: # 練習問題2
            bomb.update(screen)

        score.update(screen) # 演習1

        # ビームを更新し、画面外に出たものを削除
        new_beams = []
        for beam in beams:
            if beam.update(screen):
                new_beams.append(beam)
        beams = new_beams

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
