import typer
import cv2
from rich.console import Console
from rich.table import Table
from rich import print as rprint
from pathlib import Path
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.detector import SafeGuardDetector

app = typer.Typer(help="🦺 SafeGuard Vision - İş Güvenliği Tespit Sistemi")
console = Console()


def load_detector():
    try:
        return SafeGuardDetector()
    except RuntimeError as e:
        rprint(f"[red]Hata: {e}[/red]")
        raise typer.Exit(1)


def analyze(detector, frame, frame_id=0):
    try:
        return detector.analyze_frame(frame, frame_id)
    except RuntimeError as e:
        rprint(f"[red]Hata: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def image(
    path: str = typer.Argument(..., help="Görüntü dosyası yolu"),
    save: bool = typer.Option(False, "--save", "-s", help="Sonucu kaydet"),
):
    """Tek bir görüntüde PPE tespiti yap."""
    if not Path(path).exists():
        rprint(f"[red]Hata: Dosya bulunamadı → {path}[/red]")
        raise typer.Exit(1)

    console.print(f"[cyan]Analiz ediliyor:[/cyan] {path}")
    detector = load_detector()

    frame = cv2.imread(path)
    annotated, detections, violations = analyze(detector, frame)

    # Sonuç tablosu
    table = Table(title="Tespit Sonuçları")
    table.add_column("Nesne", style="cyan")
    table.add_column("Güven", style="green")

    for det in detections:
        table.add_row(det["label"], f"{det['confidence']:.2f}")

    console.print(table)

    if violations:
        for v in violations:
            rprint(f"[red]⚠ İHLAL: {v}[/red]")
    else:
        rprint("[green]✓ Tüm ekipmanlar mevcut, güvenli![/green]")

    if save:
        out_path = "data/output_" + Path(path).name
        cv2.imwrite(out_path, annotated)
        rprint(f"[yellow]Kaydedildi → {out_path}[/yellow]")
    else:
        cv2.imshow("SafeGuard Vision", annotated)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


@app.command()
def video(
    path: str = typer.Argument(..., help="Video dosyası yolu (0 = webcam)"),
):
    """Video veya webcam üzerinde gerçek zamanlı tespit."""
    source = 0 if path == "0" else path

    if isinstance(source, str) and not Path(source).exists():
        rprint(f"[red]Hata: Dosya bulunamadı → {path}[/red]")
        raise typer.Exit(1)

    detector = load_detector()
    cap = cv2.VideoCapture(source)

    console.print("[cyan]Başlatılıyor... Çıkmak için 'q' tuşuna bas.[/cyan]")
    frame_id = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        annotated, _, violations = analyze(detector, frame, frame_id)
        cv2.imshow("SafeGuard Vision", annotated)
        frame_id += 1

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    console.print(f"[green]Tamamlandı. {frame_id} frame işlendi.[/green]")


@app.command()
def logs():
    """Kayıtlı ihlalleri listele."""
    import pandas as pd
    log_path = "data/logs/violations.csv"

    if not Path(log_path).exists():
        rprint("[yellow]Henüz ihlal kaydı yok.[/yellow]")
        raise typer.Exit()

    df = pd.read_csv(log_path)
    table = Table(title=f"İhlal Kayıtları ({len(df)} kayıt)")
    for col in df.columns:
        table.add_column(col, style="cyan")
    for _, row in df.iterrows():
        table.add_row(*[str(v) for v in row])

    console.print(table)


if __name__ == "__main__":
    app()