"""Monta o fundo (clipes cortados em 9:16, aproximação lenta, cor e granulação) com fusões curtas."""
import subprocess, sys
C = '/home/claude/verdades/kit/clipes/'
X = 0.35
# (arquivo, início no clipe, centro horizontal do corte 0..1, brilho)
CENAS = [('m4643.mp4', 11.0, 0.56, 0.0),     # Você é a pessoa favorita de alguém... E nem sabe.
         ('m8741.mp4', 7.5, 0.40, 0.0),      # Tem gente que sorri quando o seu nome aparece no celular
         ('m51117.mp4', 0.5, 0.34, 0.0),     # Que guarda o seu áudio pra ouvir de novo
         ('m42722.mp4', 4.0, 0.55, -0.01),   # Que conta pra todo mundo das suas conquistas
         ('m4764.mp4', 0.5, 0.46, -0.01),    # Que se sente em casa só de estar com você
         ('m32131.mp4', 4.0, 0.60, 0.0),     # Então sorri...
         ('m36913.mp4', 1.0, 0.52, -0.01),   # Você deixa o mundo de alguém mais bonito
         ('m8900.mp4', 1.0, 0.45, 0.0)]      # E manda isso pra sua pessoa favorita
T = [0, 4.1, 7.2, 9.65, 12.5, 15.3, 17.3, 20.15, 25.4]

ins, fil = [], []
for i, (f, ss, px, br) in enumerate(CENAS):
    d = T[i + 1] - T[i] + (X if i < len(CENAS) - 1 else 0)
    ins += ['-ss', str(ss), '-t', f'{d:.3f}', '-i', C + f]
    fil.append(
        f"[{i}:v]fps=30,{'tpad=stop_mode=clone:stop_duration=2,' if i == len(CENAS) - 1 else ''}crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':'max(0,min(iw-ow,iw*{px}-ow/2))':'(ih-oh)/2',scale=1188:2112:flags=lanczos,setsar=1,"
        f"scale=w='trunc(1188*(1+0.05*t/{d:.3f})/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1920,"
        f"eq=saturation=0.97:contrast=1.03:brightness={br},colorbalance=rs=0.03:bs=-0.02:rh=0.02,"
        f"format=yuv420p,setpts=PTS-STARTPTS[v{i}]")
prev = 'v0'
for i in range(1, len(CENAS)):
    fil.append(f"[{prev}][v{i}]xfade=transition=fade:duration={X}:offset={T[i]:.3f}[x{i}]")
    prev = f'x{i}'
fil.append(f"[{prev}]vignette=PI/4.2,noise=alls=7:allf=t,format=yuv420p[out]")
cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fil), '-map', '[out]',
       '-t', str(T[-1]), '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '/home/claude/w/fundo.tmp.mp4']
subprocess.run(cmd, check=True)
