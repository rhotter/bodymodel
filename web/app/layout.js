export const metadata = {
  title: "Whole-body CT — bone & air",
  description: "Interactive 3D view of bone and air in a whole-body CT (TotalSegmentator s1397).",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body style={{ margin: 0, background: "#0c0d10", overflow: "hidden" }}>
        {children}
      </body>
    </html>
  );
}
