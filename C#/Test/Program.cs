using System;
using System.Windows.Forms;
using System.Drawing;

float version = 0.0f;

Application.EnableVisualStyles();
Application.SetCompatibleTextRenderingDefault(false);

Form root = new()
{
    StartPosition = FormStartPosition.Manual,
    Size = new Size(1000, 600),
    Location = new Point(200, 200),
    Icon = new Icon("images/icon.ico", 16, 16),
    Text = $"Sifter v{version:F1}",
    BackColor = Color.Magenta,
    ShowInTaskbar = false,
    TransparencyKey = Color.Magenta
};
Form bg = new()
{
    StartPosition = FormStartPosition.Manual,
    Size = root.ClientSize,
    Location = root.PointToScreen(Point.Empty),
    FormBorderStyle = FormBorderStyle.None,
    BackColor = Color.Black,
    Opacity = 0.7
};

bg.Shown += (s, e) =>
{
    root.Show();
    root.Owner = bg;
};
root.Move += (s, e) =>
{
    bg.Location = root.PointToScreen(Point.Empty);
};
root.Resize += (s, e) =>
{
    bg.Size = root.ClientSize;
};
bg.FormClosed += (s, e) =>
{
    root.Close();
};

Application.Run(bg);