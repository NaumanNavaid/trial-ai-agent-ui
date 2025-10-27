import { NextRequest, NextResponse } from "next/server";
import axios from "axios";

export async function POST(req: NextRequest) {
  const { text } = await req.json();

  try {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
    const res = await axios.post(`${apiUrl}/api/art-agent`, { text });

    console.log("FastAPI response data:", res.data);

    if (res.data.reply) {
      return NextResponse.json({ reply: res.data.reply });
    } else if (res.data.error) {
      return NextResponse.json({ error: res.data.error }, { status: res.status });
    } else {
      return NextResponse.json({ error: "Unknown response from backend" }, { status: 500 });
    }
  } catch (err: any) {
    console.error("Backend error:", err.message);
    return NextResponse.json({ error: "Backend error" }, { status: 500 });
  }
}
