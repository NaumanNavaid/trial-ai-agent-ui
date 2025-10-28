import { NextRequest, NextResponse } from "next/server";

export async function POST(req: NextRequest) {
  const { text } = await req.json();

  try {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL;
    const response = await fetch(`${apiUrl}/api/art-agent`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ text }),
    });

    if (!response.ok && response.headers.get("content-type")?.includes("application/json")) {
      const errorData = await response.json();
      // Return a 200 response with an empty body to prevent the client from crashing
      return new NextResponse("", { status: 200 });
    }

    return new NextResponse(response.body, {
      headers: { 'Content-Type': 'text/plain' },
    });
  } catch (err: any) {
    console.error("Backend error:", err.message);
    return NextResponse.json({ error: "Backend error" }, { status: 500 });
  }
}
