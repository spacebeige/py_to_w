const {
  default: makeWASocket,
  useMultiFileAuthState,
  DisconnectReason
} = require('@whiskeysockets/baileys')

const express = require('express')
const qrcode = require('qrcode-terminal')

const app = express()
app.use(express.json())

let sock
let isReady = false   // ⭐ KEY FIX

async function startWhatsApp() {
  const { state, saveCreds } = await useMultiFileAuthState('./auth')

  sock = makeWASocket({
    auth: state
  })

  sock.ev.on('creds.update', saveCreds)

  sock.ev.on('connection.update', (update) => {
    const { connection, lastDisconnect, qr } = update

    if (qr) {
      console.log('📱 Scan QR:')
      qrcode.generate(qr, { small: true })
    }

    if (connection === 'open') {
      isReady = true
      console.log('✅ WhatsApp is READY')
    }

    if (connection === 'close') {
      isReady = false
      const shouldReconnect =
        lastDisconnect?.error?.output?.statusCode !== DisconnectReason.loggedOut
      if (shouldReconnect) startWhatsApp()
    }
  })
}

app.post('/send', (req, res) => {
  if (!isReady || !sock?.user) {
    return res.status(503).json({ error: 'WhatsApp not ready' })
  }

  const { to, message } = req.body

  // ✅ respond immediately (no timeout ever)
  res.json({ status: 'queued' })

  // ✅ send in background
  setImmediate(async () => {
    try {
      await sock.sendMessage(
        `${to}@s.whatsapp.net`,
        { text: message }
      )
    } catch (e) {
      console.error("❌ Send failed:", e.message)
    }
  })
})


startWhatsApp()

app.listen(3000, () => {
  console.log('🚀 Server running on port 3000')
})
