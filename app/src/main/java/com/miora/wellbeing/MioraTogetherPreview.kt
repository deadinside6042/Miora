package com.miora.wellbeing

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowUpward
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.MoreHoriz
import androidx.compose.material.icons.filled.Pause
import androidx.compose.material.icons.filled.Spa
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val TogetherBackground = Color(0xFFF7F7F2)
private val TogetherInk = Color(0xFF344C43)
private val TogetherSage = Color(0xFF829B8D)
private val PartnerAMist = Color(0xFFE8F0EC)
private val PartnerBLavender = Color(0xFFEFEDF4)
private val MioraMist = Color(0xFFE1ECE5)
private val TogetherMuted = Color(0xFF68766F)
private val TogetherBorder = Color(0xFFE7E8E1)

private data class PreviewMessage(
    val sender: String,
    val body: String,
    val kind: PreviewMessageKind
)

private enum class PreviewMessageKind { PartnerA, PartnerB, Facilitator }

private val previewMessages = listOf(
    PreviewMessage(
        "Partner A",
        "I feel like whenever I try to talk about something that's bothering me, it turns into an argument.",
        PreviewMessageKind.PartnerA
    ),
    PreviewMessage(
        "Partner B",
        "Because it feels like I'm always being told I'm doing something wrong.",
        PreviewMessageKind.PartnerB
    ),
    PreviewMessage(
        "Partner A",
        "I'm not saying everything is your fault. I just want you to hear me.",
        PreviewMessageKind.PartnerA
    ),
    PreviewMessage(
        "Miora · Facilitator",
        "I think two different things are happening here. One of you is trying to communicate hurt, while the other is hearing criticism. We can make room for both without deciding who's right.",
        PreviewMessageKind.Facilitator
    ),
    PreviewMessage(
        "Partner B",
        "I suppose I get defensive because I feel like nothing I do is enough.",
        PreviewMessageKind.PartnerB
    ),
    PreviewMessage(
        "Partner A",
        "I didn't realise that's how it felt to you.",
        PreviewMessageKind.PartnerA
    )
)

/**
 * Static UI preview only. It is deliberately not connected to accounts,
 * invitations, shared storage, or the AI endpoint.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MioraTogetherPreviewScreen() {
    Scaffold(
        containerColor = TogetherBackground,
        contentWindowInsets = WindowInsets.navigationBars,
        bottomBar = {
            Column(
                Modifier
                    .fillMaxWidth()
                    .background(TogetherBackground)
                    .padding(horizontal = 16.dp, vertical = 10.dp)
            ) {
                OutlinedTextField(
                    value = "",
                    onValueChange = {},
                    readOnly = true,
                    modifier = Modifier.fillMaxWidth(),
                    placeholder = {
                        Text("Shared chat preview", color = TogetherMuted)
                    },
                    trailingIcon = {
                        Icon(
                            Icons.Default.ArrowUpward,
                            contentDescription = "Send disabled in preview",
                            tint = TogetherSage
                        )
                    },
                    shape = RoundedCornerShape(24.dp),
                    colors = androidx.compose.material3.OutlinedTextFieldDefaults.colors(
                        unfocusedBorderColor = TogetherBorder,
                        focusedBorderColor = TogetherSage,
                        unfocusedContainerColor = Color.White,
                        focusedContainerColor = Color.White
                    )
                )
                Spacer(Modifier.height(5.dp))
                Text(
                    "Preview only · Messages are not sent or saved",
                    color = TogetherMuted,
                    fontSize = 11.sp,
                    modifier = Modifier.align(Alignment.CenterHorizontally)
                )
            }
        }
    ) { padding ->
        Column(
            Modifier
                .fillMaxSize()
                .padding(padding)
        ) {
            TogetherHeader()
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 18.dp, vertical = 9.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                ParticipantDot("A", TogetherSage)
                Text("Partner A", color = TogetherMuted, fontSize = 12.sp)
                ParticipantDot("B", Color(0xFF938AA8))
                Text("Partner B", color = TogetherMuted, fontSize = 12.sp)
                Spacer(Modifier.weight(1f))
                Surface(
                    color = Color(0xFFE5EEE8),
                    shape = RoundedCornerShape(50)
                ) {
                    Text(
                        "SHARED SPACE",
                        color = TogetherInk,
                        fontSize = 9.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 0.7.sp,
                        modifier = Modifier.padding(horizontal = 10.dp, vertical = 6.dp)
                    )
                }
            }
            Box(
                Modifier
                    .fillMaxWidth()
                    .height(1.dp)
                    .background(TogetherBorder)
            )
            LazyColumn(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth(),
                contentPadding = androidx.compose.foundation.layout.PaddingValues(
                    horizontal = 16.dp,
                    vertical = 16.dp
                ),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                item {
                    Text(
                        "TODAY · SHARED CONVERSATION",
                        color = TogetherMuted,
                        fontSize = 10.sp,
                        fontWeight = FontWeight.SemiBold,
                        letterSpacing = 1.sp,
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(bottom = 3.dp)
                    )
                }
                items(previewMessages) { message ->
                    TogetherMessage(message)
                }
            }
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 5.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.Center
            ) {
                Icon(
                    Icons.Default.Lock,
                    contentDescription = null,
                    tint = TogetherMuted,
                    modifier = Modifier.size(13.dp)
                )
                Spacer(Modifier.width(5.dp))
                Text(
                    "Individual conversations stay private",
                    color = TogetherMuted,
                    fontSize = 11.sp
                )
            }
        }
    }
}

@Composable
private fun TogetherHeader() {
    Row(
        Modifier
            .fillMaxWidth()
            .padding(start = 18.dp, end = 10.dp, top = 16.dp, bottom = 8.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Surface(
            color = Color(0xFFE6EEE8),
            shape = RoundedCornerShape(15.dp)
        ) {
            Icon(
                Icons.Default.Spa,
                contentDescription = null,
                tint = TogetherInk,
                modifier = Modifier.padding(10.dp).size(23.dp)
            )
        }
        Spacer(Modifier.width(11.dp))
        Column(Modifier.weight(1f)) {
            Text(
                "Miora Together",
                color = TogetherInk,
                fontSize = 19.sp,
                fontWeight = FontWeight.SemiBold
            )
            Text(
                "A shared space for both of you",
                color = TogetherMuted,
                fontSize = 12.sp
            )
        }
        IconButton(onClick = {}) {
            Icon(
                Icons.Default.Pause,
                contentDescription = "Pause control preview",
                tint = TogetherInk
            )
        }
        IconButton(onClick = {}) {
            Icon(
                Icons.Default.MoreHoriz,
                contentDescription = "More options preview",
                tint = TogetherInk
            )
        }
    }
}

@Composable
private fun ParticipantDot(initial: String, tint: Color) {
    Surface(color = tint, shape = CircleShape, modifier = Modifier.size(25.dp)) {
        Box(contentAlignment = Alignment.Center) {
            Text(initial, color = Color.White, fontSize = 11.sp, fontWeight = FontWeight.Bold)
        }
    }
}

@Composable
private fun TogetherMessage(message: PreviewMessage) {
    val isPartnerA = message.kind == PreviewMessageKind.PartnerA
    val isPartnerB = message.kind == PreviewMessageKind.PartnerB
    val surfaceColor = when (message.kind) {
        PreviewMessageKind.PartnerA -> PartnerAMist
        PreviewMessageKind.PartnerB -> PartnerBLavender
        PreviewMessageKind.Facilitator -> MioraMist
    }
    val senderColor = when (message.kind) {
        PreviewMessageKind.PartnerA -> TogetherSage
        PreviewMessageKind.PartnerB -> Color(0xFF807794)
        PreviewMessageKind.Facilitator -> Color(0xFF527765)
    }
    val alignment = if (isPartnerA) Alignment.End else Alignment.Start

    Row(
        Modifier.fillMaxWidth(),
        horizontalArrangement = if (alignment == Alignment.End) Arrangement.End else Arrangement.Start
    ) {
        Card(
            modifier = Modifier.fillMaxWidth(if (message.kind == PreviewMessageKind.Facilitator) 0.96f else 0.88f),
            colors = CardDefaults.cardColors(containerColor = surfaceColor),
            shape = RoundedCornerShape(19.dp),
            elevation = CardDefaults.cardElevation(defaultElevation = 0.dp)
        ) {
            Column(Modifier.padding(horizontal = 15.dp, vertical = 12.dp)) {
                Text(
                    message.sender,
                    color = senderColor,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold
                )
                Spacer(Modifier.height(5.dp))
                Text(
                    message.body,
                    color = TogetherInk,
                    fontSize = 14.sp,
                    lineHeight = 20.sp
                )
            }
        }
    }
}

@Preview(showBackground = true, showSystemUi = true)
@Composable
private fun MioraTogetherPreview() {
    MaterialTheme {
        MioraTogetherPreviewScreen()
    }
}
