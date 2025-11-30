import express from "express";
import bodyParser from "body-parser";
import fetch from "node-fetch";
import dotenv from "dotenv";

dotenv.config();

const app = express();
const port = 3000;

app.use(bodyParser.json());

app.get("/", (req, res) => {
  res.send("Backend up ✅");
});

app.post("/api/chat", async (req, res) => {
  try {
    const { message } = req.body || {};
    console.log("📝 User:", message);

    if (!message) return res.json({ answer: "Please send a message" });

    const response = await fetch("https://openrouter.ai/api/v1/chat/completions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${process.env.OPENROUTER_API_KEY}`,
      },
      body: JSON.stringify({
        model: "gpt-4o-mini",   // or any OpenRouter model you want
        messages: [{ role: "user", content: message }],
        max_tokens: 300,
        temperature: 0.7,
      }),
    });

    const data = await response.json();
    console.log("💾 OpenRouter response:", data);

    // OpenRouter response format is similar to OpenAI
    const answer = data.choices?.[0]?.message?.content || "No response from AI";
    console.log("🤖 AI:", answer);

    res.json({ answer });

  } catch (err) {
    console.error("🔥 Backend Error:", err);
    res.status(500).json({ error: err.message });
  }
});

app.listen(port, () => {
  console.log(`Backend listening at http://localhost:${port}`);
});
