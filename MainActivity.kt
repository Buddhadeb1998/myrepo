package com.nyayapath.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Send
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

private val Ink = Color(0xFF172A3A)
private val Teal = Color(0xFF1C7774)
private val Cream = Color(0xFFF7F5F0)
private val Muted = Color(0xFF6D7B83)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { DivorceGuideApp() }
    }
}

data class ChatLine(val text: String, val fromUser: Boolean)

@Composable
fun DivorceGuideApp() {
    var screen by remember { mutableStateOf("home") }
    var sessionId by remember { mutableStateOf<String?>(null) }
    var journeyStep by remember { mutableIntStateOf(0) }
    var marriageLaw by remember { mutableStateOf("Hindu Marriage Act") }
    var consent by remember { mutableStateOf("Not sure yet") }
    var children by remember { mutableStateOf("No") }
    var concern by remember { mutableStateOf("Divorce process") }
    var initialJourneyPrompt by remember { mutableStateOf("") }
    val chatLines = remember { mutableStateListOf<ChatLine>() }

    MaterialTheme(colorScheme = lightColorScheme(primary = Teal, background = Cream, surface = Color.White)) {
        when (screen) {
            "home" -> HomeScreen(
                onJourney = { journeyStep = 0; screen = "journey" },
                onChat = { screen = "chat" },
                onTopics = { screen = "topics" }
            )
            "journey" -> JourneyScreen(
                step = journeyStep,
                marriageLaw = marriageLaw, onLaw = { marriageLaw = it },
                consent = consent, onConsent = { consent = it },
                children = children, onChildren = { children = it },
                concern = concern, onConcern = { concern = it },
                onBack = { if (journeyStep == 0) screen = "home" else journeyStep-- },
                onNext = {
                    if (journeyStep < 3) journeyStep++ else {
                        initialJourneyPrompt = "Please guide me through my divorce situation. Marriage law: $marriageLaw. Spouse consent: $consent. Children: $children. Main concern: $concern. Ask any necessary clarification and provide general information based on the supported legal knowledge base."
                        screen = "chat"
                    }
                }
            )
            "topics" -> TopicsScreen(onBack = { screen = "home" }, onSelect = { q ->
                initialJourneyPrompt = q
                screen = "chat"
            })
            else -> ChatScreen(
                lines = chatLines,
                initialDraft = initialJourneyPrompt,
                sessionId = sessionId,
                onSession = { sessionId = it },
                onDraftConsumed = { initialJourneyPrompt = "" },
                onBack = { screen = "home" }
            )
        }
    }
}

@Composable
fun HomeScreen(onJourney: () -> Unit, onChat: () -> Unit, onTopics: () -> Unit) {
    Column(Modifier.fillMaxSize().background(Cream).padding(22.dp)) {
        Spacer(Modifier.height(22.dp))
        Text("NYAYAPATH", color = Teal, fontSize = 13.sp, fontWeight = FontWeight.Bold, letterSpacing = 3.sp)
        Spacer(Modifier.height(24.dp))
        Text("A clearer path\nthrough a difficult time.", color = Ink, fontSize = 31.sp, lineHeight = 37.sp, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.height(10.dp))
        Text("Understand your divorce-related rights, one step at a time.", color = Muted, fontSize = 15.sp)
        Spacer(Modifier.height(26.dp))
        Card(colors = CardDefaults.cardColors(containerColor = Ink), shape = RoundedCornerShape(26.dp), modifier = Modifier.fillMaxWidth().clickable { onJourney() }) {
            Column(Modifier.padding(22.dp)) {
                Text("YOUR PERSONAL GUIDE", color = Color(0xFF9ED5CC), fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp)
                Spacer(Modifier.height(12.dp))
                Text("My Divorce Journey", color = Color.White, fontSize = 24.sp, fontWeight = FontWeight.SemiBold)
                Spacer(Modifier.height(8.dp))
                Text("Answer a few simple questions and explore the legal information relevant to your situation.", color = Color(0xFFD7E1E3), fontSize = 14.sp)
                Spacer(Modifier.height(18.dp))
                Button(onClick = onJourney, colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF9ED5CC), contentColor = Ink)) { Text("Start my journey") }
            }
        }
        Spacer(Modifier.height(16.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            SmallFeature("Ask the legal guide", "Chat", Modifier.weight(1f), onChat)
            SmallFeature("Explore topics", "Sections 13–26", Modifier.weight(1f), onTopics)
        }
        Spacer(Modifier.weight(1f))
        Text("General legal information only. Not a substitute for advice from a qualified advocate.", color = Muted, fontSize = 11.sp)
    }
}

@Composable
fun SmallFeature(title: String, subtitle: String, modifier: Modifier, onClick: () -> Unit) {
    Card(modifier = modifier.clickable { onClick() }, colors = CardDefaults.cardColors(containerColor = Color.White), shape = RoundedCornerShape(20.dp)) {
        Column(Modifier.padding(16.dp)) {
            Text(subtitle.uppercase(), color = Teal, fontSize = 10.sp, fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(9.dp))
            Text(title, color = Ink, fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
        }
    }
}

@Composable
fun JourneyScreen(
    step: Int, marriageLaw: String, onLaw: (String) -> Unit,
    consent: String, onConsent: (String) -> Unit,
    children: String, onChildren: (String) -> Unit,
    concern: String, onConcern: (String) -> Unit,
    onBack: () -> Unit, onNext: () -> Unit
) {
    val titles = listOf("First, the marriage law", "Where do things stand?", "Are children involved?", "What would you like help with?")
    Column(Modifier.fillMaxSize().background(Cream).padding(22.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, contentDescription = "Back", tint = Ink) }
            Text("MY DIVORCE JOURNEY", color = Teal, fontWeight = FontWeight.Bold, fontSize = 12.sp, letterSpacing = 1.4.sp)
        }
        Spacer(Modifier.height(14.dp))
        LinearProgressIndicator(progress = { (step + 1) / 4f }, modifier = Modifier.fillMaxWidth(), color = Teal, trackColor = Color(0xFFE2E8E4))
        Spacer(Modifier.height(28.dp))
        Text("STEP ${step + 1} OF 4", color = Teal, fontSize = 11.sp, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(8.dp))
        Text(titles[step], color = Ink, fontSize = 27.sp, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.height(10.dp))
        Text("Your answers help us understand which information may be relevant. You can ask for clarification at any time.", color = Muted, fontSize = 14.sp)
        Spacer(Modifier.height(24.dp))
        when (step) {
            0 -> ChoiceList(listOf("Hindu Marriage Act", "Special Marriage Act", "Another law / Not sure"), marriageLaw, onLaw)
            1 -> ChoiceList(listOf("Both spouses agree", "Only I want divorce", "My spouse wants divorce", "Not sure yet"), consent, onConsent)
            2 -> ChoiceList(listOf("No", "Yes", "Prefer not to say"), children, onChildren)
            3 -> ChoiceList(listOf("Divorce process", "Mutual consent divorce", "Maintenance / Alimony", "Child custody", "I am not sure yet"), concern, onConcern)
        }
        Spacer(Modifier.weight(1f))
        Button(onClick = onNext, modifier = Modifier.fillMaxWidth().height(54.dp), shape = RoundedCornerShape(16.dp)) {
            Text(if (step == 3) "See my guidance" else "Continue")
        }
        Spacer(Modifier.height(10.dp))
        Text("Your answers are sent to the secure app backend to prepare a response. Avoid entering highly sensitive details.", color = Muted, fontSize = 10.sp)
    }
}

@Composable
fun ChoiceList(options: List<String>, selected: String, onSelect: (String) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        options.forEach { option ->
            Card(
                modifier = Modifier.fillMaxWidth().clickable { onSelect(option) },
                colors = CardDefaults.cardColors(containerColor = if (selected == option) Color(0xFFE0EFEB) else Color.White),
                border = if (selected == option) androidx.compose.foundation.BorderStroke(1.dp, Teal) else null,
                shape = RoundedCornerShape(16.dp)
            ) {
                Row(Modifier.padding(17.dp), verticalAlignment = Alignment.CenterVertically) {
                    RadioButton(selected == option, onClick = { onSelect(option) }, colors = RadioButtonDefaults.colors(selectedColor = Teal))
                    Spacer(Modifier.width(8.dp)); Text(option, color = Ink, fontSize = 15.sp)
                }
            }
        }
    }
}

@Composable
fun TopicsScreen(onBack: () -> Unit, onSelect: (String) -> Unit) {
    val topics = listOf(
        "Divorce — Section 13" to "What are the grounds for contested divorce?",
        "Mutual consent — Section 13B" to "What are the conditions for mutual consent divorce?",
        "Interim maintenance — Section 24" to "What is interim maintenance under Section 24?",
        "Permanent alimony — Section 25" to "What is permanent alimony under Section 25?",
        "Child custody — Section 26" to "How does Section 26 deal with child custody?"
    )
    Column(Modifier.fillMaxSize().background(Cream).padding(22.dp)) {
        IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, contentDescription = "Back", tint = Ink) }
        Text("Explore legal topics", color = Ink, fontSize = 27.sp, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.height(18.dp))
        topics.forEach { (title, question) ->
            Card(Modifier.fillMaxWidth().padding(bottom = 10.dp).clickable { onSelect(question) }, colors = CardDefaults.cardColors(containerColor = Color.White), shape = RoundedCornerShape(17.dp)) {
                Column(Modifier.padding(17.dp)) {
                    Text(title, color = Ink, fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                    Spacer(Modifier.height(4.dp)); Text("Ask about this topic →", color = Teal, fontSize = 13.sp)
                }
            }
        }
    }
}

@Composable
fun ChatScreen(lines: MutableList<ChatLine>, initialDraft: String, sessionId: String?, onSession: (String) -> Unit, onDraftConsumed: () -> Unit, onBack: () -> Unit) {
    var input by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf("") }
    val scope = rememberCoroutineScope()

    fun submit(questionText: String) {
        val question = questionText.trim()
        if (question.isBlank() || loading) return
        lines.add(ChatLine(question, true))
        loading = true
        error = ""
        scope.launch {
            try {
                val result = withContext(Dispatchers.IO) { sendQuestion(question, sessionId) }
                onSession(result.first)
                lines.add(ChatLine(result.second, false))
            } catch (e: Exception) {
                error = "Could not connect to the legal assistant. Check your internet connection and backend URL."
            } finally {
                loading = false
            }
        }
    }

    // Journey and topic shortcuts are sent automatically when this screen opens.
    LaunchedEffect(initialDraft) {
        if (initialDraft.isNotBlank()) {
            submit(initialDraft)
            onDraftConsumed()
        }
    }

    Column(Modifier.fillMaxSize().background(Cream)) {
        Row(Modifier.fillMaxWidth().padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, contentDescription = "Back", tint = Ink) }
            Column {
                Text("Legal Guide", color = Ink, fontWeight = FontWeight.SemiBold, fontSize = 18.sp)
                Text("Divorce information assistant", color = Muted, fontSize = 11.sp)
            }
        }
        LazyColumn(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            if (lines.isEmpty()) item {
                Text("Ask a question about divorce, maintenance, alimony or child custody.", color = Muted, modifier = Modifier.padding(12.dp))
            }
            items(lines) { line ->
                Row(Modifier.fillMaxWidth(), horizontalArrangement = if (line.fromUser) Arrangement.End else Arrangement.Start) {
                    Surface(color = if (line.fromUser) Ink else Color.White, shape = RoundedCornerShape(18.dp), modifier = Modifier.widthIn(max = 310.dp)) {
                        Text(line.text, color = if (line.fromUser) Color.White else Ink, modifier = Modifier.padding(14.dp), fontSize = 14.sp)
                    }
                }
            }
            if (loading) item { Text("Preparing guidance…", color = Teal, modifier = Modifier.padding(8.dp)) }
            if (error.isNotBlank()) item { Text(error, color = Color(0xFFB3261E), modifier = Modifier.padding(8.dp), fontSize = 12.sp) }
        }
        Row(Modifier.fillMaxWidth().background(Color.White).padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            BasicTextField(value = input, onValueChange = { input = it }, modifier = Modifier.weight(1f).padding(12.dp), decorationBox = { inner ->
                if (input.isBlank()) Text("Write your question…", color = Muted)
                inner()
            })
            IconButton(enabled = input.isNotBlank() && !loading, onClick = {
                val question = input.trim()
                input = ""
                submit(question)
            }) { Icon(Icons.Default.Send, contentDescription = "Send", tint = Teal) }
        }
        Text("General legal information only — consult a qualified advocate for advice.", color = Muted, fontSize = 10.sp, modifier = Modifier.background(Color.White).fillMaxWidth().padding(start = 14.dp, end = 14.dp, bottom = 10.dp))
    }
}

private fun sendQuestion(question: String, sessionId: String?): Pair<String, String> {
    val url = URL(BuildConfig.API_BASE_URL.trimEnd('/') + "/chat")
    val connection = (url.openConnection() as HttpURLConnection).apply {
        requestMethod = "POST"; connectTimeout = 20000; readTimeout = 90000
        doOutput = true; setRequestProperty("Content-Type", "application/json")
    }
    val body = JSONObject().put("question", question).put("mode", "chat")
    if (sessionId != null) body.put("session_id", sessionId)
    connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
    val code = connection.responseCode
    val stream = if (code in 200..299) connection.inputStream else connection.errorStream
    val response = stream.bufferedReader().use { it.readText() }
    connection.disconnect()
    if (code !in 200..299) throw IllegalStateException(response)
    val json = JSONObject(response)
    return Pair(json.getString("session_id"), json.getString("answer"))
}
