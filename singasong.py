import time
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.align import Align

console = Console()

lyrics_simple = [
    ("Hết kháng chiến nếu con còn chưa về...", 3.75),
    ("Mẹ ơi! Vui lên", 2),
    ("Mẹ có đứa con anh hùng", 1.5),
    ("Đem thanh xuân gieo tự do cho đất nước", 4),
    ("Với con thế thôi!", 1.25),
    ("Còn gì đẹp hơn...", 2.5),
]

delays_between_lyrics = [0, 1.5, 0.75, 1.5, 1, 0.25]
song_title = "Còn gì đẹp hơn"

# --- Bắt đầu phần chuyển đổi dữ liệu ---
lyrics = {}
current_time_ms = 0
for i, (sentence, sentence_duration) in enumerate(lyrics_simple):
    # Cộng thêm độ trễ giữa các câu
    current_time_ms += delays_between_lyrics[i] * 1000

    words_list = []
    # Phân tách câu thành các từ
    words = sentence.split()
    # Tính thời gian trung bình cho mỗi từ
    word_duration_ms = (sentence_duration * 1000) / len(words)
    
    for word in words:
        # Thời gian của từ là thời điểm bắt đầu
        words_list.append({"time": int(current_time_ms), "text": word})
        # Cộng dồn thời gian để tính thời gian bắt đầu của từ tiếp theo
        current_time_ms += word_duration_ms
    
    lyrics[f"sentence{i}"] = words_list
# --- Kết thúc phần chuyển đổi dữ liệu ---

def format_time(ms):
    seconds = int(ms // 1000)
    minutes = int(seconds // 60)
    seconds = int(seconds % 60)
    return f"{minutes:02d}:{seconds:02d}"

def get_current_sentence(current_time):
    for sentence_key, words in lyrics.items():
        if not words: continue
        start_time = words[0]['time']
        end_time = words[-1]['time'] + 1000
        if start_time <= current_time <= end_time:
            return sentence_key, words
    return None, None

def get_next_sentence(current_time):
    for sentence_key, words in lyrics.items():
        if not words: continue
        if words[0]['time'] > current_time:
            return sentence_key, words
    return None, None

def create_lyrics_text(sentence_words, current_time, is_current=True):
    if not sentence_words:
        return Text("")
    text = Text()
    for word in sentence_words:
        word_end_time = word['time'] + (500 if is_current else 0)
        if is_current and word['time'] <= current_time <= word_end_time:
            text.append(word['text'] + " ", style="bold yellow on dark_blue")
        elif word['time'] <= current_time:
            text.append(word['text'] + " ", style="dim white")
        else:
            text.append(word['text'] + " ", style="white")
    return text

def create_progress_bar(current_time, total_duration):
    progress = Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(complete_style="green", finished_style="bright_green"),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TextColumn(f"[yellow]{format_time(current_time)}[/yellow]"),
        console=console
    )
    task = progress.add_task("🎵 Đang phát...", total=total_duration)
    progress.update(task, completed=current_time)
    return progress

def create_karaoke_layout(current_time):
    layout = Layout()
    if not lyrics:
        return Panel(Text("Không có dữ liệu lời bài hát.", justify="center"))
    
    last_sentence = list(lyrics.values())[-1]
    total_duration = last_sentence[-1]['time']
    layout.split_column(
        Layout(name="header", size=4),
        Layout(name="progress", size=3),
        Layout(name="main", size=10),
        Layout(name="footer", size=3)
    )
    # Header
    title_text = Text("🎵 KARAOKE PLAYER", style="bold cyan", justify="center")
    subtitle_text = Text(song_title, style="italic cyan", justify="center")
    time_text = Text(f"⏰ {format_time(current_time)} / {format_time(total_duration)}", style="yellow", justify="center")
    header_content = Layout()
    header_content.split_column(
        Layout(title_text),
        Layout(subtitle_text),
        Layout(time_text)
    )
    header_panel = Panel(header_content, style="cyan", border_style="bright_cyan")
    layout["header"].update(header_panel)
    # Progress bar
    progress = create_progress_bar(current_time, total_duration)
    progress_panel = Panel(progress, style="green", border_style="bright_green")
    layout["progress"].update(progress_panel)
    # Main content
    current_sentence_key, current_sentence_words = get_current_sentence(current_time)
    next_sentence_key, next_sentence_words = get_next_sentence(current_time)
    main_content = Layout()
    main_content.split_column(
        Layout(name="current", size=5),
        Layout(name="next", size=5)
    )
    if current_sentence_words:
        current_text = create_lyrics_text(current_sentence_words, current_time, True)
        current_content = Layout()
        current_content.split_column(
            Layout(Text("🎤 ĐANG HÁT", style="bold green", justify="center")),
            Layout(Align(current_text, align="center"))
        )
        current_panel = Panel(current_content, title="🎤 Câu hiện tại", style="green", border_style="bright_green")
        main_content["current"].update(current_panel)
    else:
        main_content["current"].update(Panel("", title="🎤 Câu hiện tại", style="green", border_style="bright_green"))
    if next_sentence_words:
        next_text = create_lyrics_text(next_sentence_words, current_time, False)
        next_content = Layout()
        next_content.split_column(
            Layout(Text("⏭️ TIẾP THEO", style="bold blue", justify="center")),
            Layout(Align(next_text, align="center"))
        )
        next_panel = Panel(next_content, title="⏭️ Câu tiếp theo", style="blue", border_style="bright_blue")
        main_content["next"].update(next_panel)
    else:
        main_content["next"].update(Panel("", title="⏭️ Câu tiếp theo", style="blue", border_style="bright_blue"))
    layout["main"].update(main_content)
    controls_text = Text("🎮 Điều khiển: Ctrl+C để dừng | 🎵 Đang phát...", style="yellow", justify="center")
    footer_panel = Panel(controls_text, style="yellow", border_style="bright_yellow")
    layout["footer"].update(footer_panel)
    return layout

def play_karaoke_rich():
    console.print("[bold green]🎵 Bắt đầu phát karaoke với Rich...[/bold green]")
    console.print("[yellow]Nhấn Ctrl+C để dừng[/yellow]")
    time.sleep(2)
    start_time = time.time() * 1000
    try:
        with Live(create_karaoke_layout(0), refresh_per_second=10, screen=True) as live:
            while True:
                current_time = (time.time() * 1000) - start_time
                live.update(create_karaoke_layout(current_time))
                last_sentence = list(lyrics.values())[-1]
                if current_time > last_sentence[-1]['time'] + 3000:
                    console.print("[bold green]🎉 Bài hát đã kết thúc![/bold green]")
                    break
                time.sleep(0.1)
    except KeyboardInterrupt:
        console.print("[bold red]⏹️ Đã dừng karaoke[/bold red]")

def main():
    console.clear()
    total_sentences = len(lyrics)
    if not lyrics:
        console.print("Không có dữ liệu lời bài hát. Vui lòng thêm dữ liệu vào biến `lyrics_simple`.")
        return
        
    last_sentence = list(lyrics.values())[-1]
    total_duration = last_sentence[-1]['time']
    info_table = Table(title="📊 Thông tin bài hát", show_header=True, header_style="bold magenta")
    info_table.add_column("Mục", style="cyan", justify="center")
    info_table.add_column("Chi tiết", style="green", justify="center")
    info_table.add_row("📝 Số câu", str(total_sentences))
    info_table.add_row("⏱️ Thời lượng", format_time(total_duration))
    console.print(info_table)
    console.print()
    input("Nhấn Enter để bắt đầu karaoke...")
    play_karaoke_rich()

if __name__ == "__main__":
    main()