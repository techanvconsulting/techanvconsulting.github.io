"""OpenArmor. The log a person can see is wiped; the record taken in the kernel is still there."""
from kit import *

SLUG = "openarmor"
BEAT = 60 / 127.7


def B(n):
    return n * BEAT


END = B(37)
SECONDS = round((END + 2.8) * 60) / 60

# ---- material -------------------------------------------------------------
NOISE = [
    ("PROCESS", "svchost.exe", "-k netsvcs -p"), ("FILE", "explorer.exe", r"reads Desktop\desktop.ini"),
    ("REGISTRY", "explorer.exe", r"HKCU\Software\Classes"), ("FILE", "SearchHost.exe", r"writes index\00012.dat"),
    ("PROCESS", "conhost.exe", "0x4"), ("REGISTRY", "services.exe", r"HKLM\System\Services"),
    ("FILE", "mspaint.exe", r"writes Pictures\plan.png"), ("PROCESS", "taskhostw.exe", "-RegisterDevice"),
    ("FILE", "svchost.exe", r"writes Logs\update.etl"), ("REGISTRY", "winlogon.exe", r"HKLM\Software\Winlogon"),
    ("PROCESS", "dllhost.exe", "/Processid:{0B1C}"), ("FILE", "notepad.exe", r"writes Documents\todo.txt"),
    ("REGISTRY", "spoolsv.exe", r"HKLM\System\Print"), ("FILE", "mmc.exe", r"reads System32\eventvwr.msc"),
]
# type, process, full detail, short detail, tree level
KEY = [
    ("PROCESS", "winword.exe", "opens invoice.docx", "opens invoice.docx", 0),
    ("PROCESS", "powershell.exe", "-WindowStyle Hidden -File update.ps1", "-File update.ps1", 1),
    ("FILE", "powershell.exe", r"writes C:\Users\Public\helper.exe", r"writes Public\helper.exe", 2),
    ("REGISTRY", "powershell.exe", r"sets HKCU\...\CurrentVersion\Run", r"sets HKCU\...\Run", 2),
    ("PROCESS", "wevtutil.exe", "cl Security", "cl Security", 2),
]
T_KEY = [0, B(5), B(6), B(7), B(9)]
WIPE = B(11)
SLOT = 3  # row slot where winword.exe comes to rest
RUN = 58  # rows that pass during the opening
CODE_HIT = 1421
# From edrav2/iprj/edrdrv/src/procmon.cpp in github.com/openarmor/openarmor (MIT). (line number, text)
CODE = [
    (1203, 'NTSTATUS sendProcessCreate(PEPROCESS pProcess, HANDLE nProcessId,'),
    (1204, '  PPS_CREATE_NOTIFY_INFO pCreateInfo, procmon::Context* pProcessCtx)'),
    (1205, '{'),
    (1206, '  constexpr SysmonEvent eEvent = SysmonEvent::ProcessCreate;'),
    (1207, ''),
    (1208, '  if (!isEventEnabled(eEvent))'),
    (1209, '    return STATUS_SUCCESS;'),
    (1210, ''),
    (1211, '  if (pProcessCtx == nullptr || pProcessCtx->processInfo.pusImageName == nullptr)'),
    (1212, '  {'),
    (1213, '    LOGINFO2("sendEvent: %u (ProcessCreate), pid: %Iu, parent: %Iu.\\r\\n", (ULONG)eEvent,'),
    (1214, '      (ULONG_PTR)nProcessId, (ULONG_PTR)pCreateInfo->ParentProcessId);'),
    (1215, '  }'),
    (1216, '  else'),
    (1217, '  {'),
    (1218, '    LOGINFO2("sendEvent: %u (ProcessCreate), pid: %Iu, parent: %Iu, imagePath: <%wZ>.\\r\\n", (ULO'),
    (1219, '      (ULONG_PTR)nProcessId, (ULONG_PTR)pCreateInfo->ParentProcessId, pProcessCtx->processInfo.p'),
    (1220, '  }'),
    (1221, ''),
    (1222, '  KERNEL_USER_TIMES Times = {};'),
    (1223, '  IFERR_LOG(getProcessTimes(pProcess, &Times));'),
    (1224, ''),
    (1225, '  PagedLbvsSerializer<EventField> serializer;'),
    (1226, '  if (!serializer.write(EvFld::RawEventId, uint16_t(eEvent))) return STATUS_NO_MEMORY;'),
    (1227, '  //if (!serializer.write(EvFld::Time, getSystemTime())) return STATUS_NO_MEMORY;'),
    (1228, '  if (!serializer.write(EvFld::TickTime, getTickCount64())) return STATUS_NO_MEMORY;'),
    (1229, '  if (!serializer.write(EvFld::ProcessPid, (uint32_t)(ULONG_PTR)nProcessId)) return STATUS_NO_ME'),
    (1230, '  if (!serializer.write(EvFld::ProcessCreationTime, (Times.CreateTime.QuadPart - 116444736000000'),
    (1231, '  if (!serializer.write(EvFld::ProcessParentPid, (uint64_t)(ULONG_PTR)pCreateInfo->ParentProcess'),
    (1232, '  if(pCreateInfo->CreatingThreadId.UniqueProcess != pCreateInfo->ParentProcessId)'),
    (1233, '    if (!serializer.write(EvFld::ProcessCreatorPid, (uint32_t)(ULONG_PTR)pCreateInfo->CreatingTh'),
    (1234, '  if (pCreateInfo->CommandLine != nullptr)'),
    (1235, '    if (!write(serializer, EvFld::ProcessCmdLine, pCreateInfo->CommandLine)) return STATUS_NO_ME'),
    (1236, '  if (pCreateInfo->FileOpenNameAvailable && pCreateInfo->ImageFileName != nullptr)'),
    (1237, '    if (!write(serializer, EvFld::ProcessImageFile, pCreateInfo->ImageFileName)) return STATUS_N'),
    (1238, ''),
    (1239, '  HANDLE hToken = nullptr;'),
    (1240, '  IFERR_LOG(getProcessToken(pProcess, &hToken), "Can\'t get process token, pid: %Iu", (ULONG_PTR)'),
    (1241, '  if (hToken != nullptr)'),
    (1242, '  {'),
    (1243, '    __try'),
    (1244, '    {'),
    (1245, '      // Get user name'),
    (1246, '      DECLARE_UNICODE_STRING_SIZE(usSID, c_nMaxStringSidSizeCh);'),
    (1247, '      NTSTATUS ns = getTokenSid(hToken, &usSID);'),
    (1248, '      IFERR_LOG(ns, "Can\'t get process user SID, pid: %Iu", (ULONG_PTR)nProcessId);'),
    (1249, '      if (NT_SUCCESS(ns))'),
    (1250, '        if (!write(serializer, EvFld::ProcessUserSid, &usSID)) return STATUS_NO_MEMORY;'),
    (1251, ''),
    (1252, '      // Get TOKEN_ELEVATION'),
    (1253, '      bool fElevated = false;'),
    (1254, '      ns = checkTokenElevation(hToken, &fElevated);'),
    (1255, '      IFERR_LOG(ns, "Can\'t checkTokenElevation, pid: %Iu", (ULONG_PTR)nProcessId);'),
    (1256, '      if (NT_SUCCESS(ns))'),
    (1257, '        if (!serializer.write(EvFld::ProcessIsElevated, fElevated)) return STATUS_NO_MEMORY;'),
    (1258, ''),
    (1259, '      // Get TOKEN_ELEVATION_TYPE'),
    (1260, '      TOKEN_ELEVATION_TYPE eElevationType = TokenElevationTypeDefault;'),
    (1261, '      ns = getTokenElevationType(hToken, &eElevationType);'),
    (1312, 'VOID notifyOnCreateProcess(_Inout_ PEPROCESS pProcess,'),
    (1313, '  _In_ HANDLE nProcessId, _In_opt_ PPS_CREATE_NOTIFY_INFO pCreateInfo)'),
    (1314, '{'),
    (1315, '  // Process start'),
    (1316, '  if (pCreateInfo != NULL)'),
    (1317, '  {'),
    (1318, '    procmon::Context* pNewProcessCtx = nullptr;'),
    (1319, '    procmon::Context* pParentProcessCtx = nullptr;'),
    (1320, '    __try'),
    (1321, '    {'),
    (1322, '      IFERR_LOG(procmon::fillContext(nProcessId, nullptr, &pNewProcessCtx));'),
    (1323, '      IFERR_LOG(procmon::fillContext(pCreateInfo->CreatingThreadId.UniqueProcess,'),
    (1324, '        nullptr, &pParentProcessCtx));'),
    (1325, ''),
    (1326, '      // logging'),
    (1327, '      PRESET_UNICODE_STRING(usImagePath, L"UNKNOWN");'),
    (1328, '      PCUNICODE_STRING pusImageName = (pNewProcessCtx != nullptr && pNewProcessCtx->_fIsFilled) '),
    (1329, '        pNewProcessCtx->processInfo.pusImageName : &usImagePath;'),
    (1330, '      LOGINFO3("Process %Id is created, creator: %Id, image: <%wZ>.\\r\\n", (ULONG_PTR)nProcessId,'),
    (1331, '        (ULONG_PTR)pCreateInfo->CreatingThreadId.UniqueProcess, pusImageName);'),
    (1332, ''),
    (1333, '      // Call callbacks'),
    (1334, '      if (pNewProcessCtx != nullptr && pParentProcessCtx != nullptr)'),
    (1335, '      {'),
    (1336, '        // objmon'),
    (1337, '        objmon::detail::notifyOnProcessCreation(pNewProcessCtx, pParentProcessCtx);'),
    (1338, ''),
    (1339, '        if (!pCreateInfo->IsSubsystemProcess)'),
    (1340, '        {'),
    (1341, '          dllinj::detail::notifyOnProcessCreation(pNewProcessCtx, pParentProcessCtx);'),
    (1342, '        }'),
    (1343, '      }'),
    (1344, ''),
    (1345, '      if (g_pCommonData->fEnableMonitoring && !isProcessInWhiteList(pNewProcessCtx))'),
    (1410, ''),
    (1411, '//'),
    (1412, '//'),
    (1413, '//'),
    (1414, 'NTSTATUS initialize()'),
    (1415, '{'),
    (1416, '  LOGINFO2("Enable Process context.\\r\\n");'),
    (1417, ''),
    (1418, '  if (g_pCommonData->fProcCtxNotificationIsStarted)'),
    (1419, '    return LOGERROR(STATUS_ALREADY_REGISTERED);'),
    (1420, ''),
    (1421, '  IFERR_RET(PsSetCreateProcessNotifyRoutineEx(&notifyOnCreateProcess, FALSE));'),
    (1422, ''),
    (1423, '  g_pCommonData->fProcCtxNotificationIsStarted = TRUE;'),
    (1424, ''),
    (1425, '  // load configs'),
    (1426, '  IFERR_LOG(loadRulesFromConfig(ProcessOption::Trusted));'),
    (1427, '  IFERR_LOG(loadRulesFromConfig(ProcessOption::Protected));'),
    (1428, '  IFERR_LOG(loadRulesFromConfig(ProcessOption::EnableInject));'),
    (1429, '  IFERR_LOG(loadRulesFromConfig(ProcessOption::SendEvent));'),
    (1430, ''),
    (1431, '  // Mark spec process'),
    (1432, '  {'),
    (1433, '    HANDLE* pProcessArray = nullptr;'),
    (1434, '    size_t nProcessCount = 0;'),
    (1435, '    __try'),
    (1436, '    {'),
    (1437, '      IFERR_LOG(getProcessList(&pProcessArray, &nProcessCount));'),
    (1438, ''),
    (1439, '      // Init Interesting processes'),
]


def geo(g):
    if g.wide:
        return dict(head=196, hs=84, top=290, pitch=62, fs=30, bottom=1080)
    return dict(head=430, hs=80, top=520, pitch=84, fs=34, bottom=1920)


def stamp(j):
    ms = 43000 + j * 130 + int(rnd(j, 3) * 120)
    return f"09:41:{ms // 1000:02d}.{ms % 1000:03d}"


def cells(g, ev, j, fs):
    """(x offset, text, is_strong) for one event row."""
    kind, proc, full, short = ev[0], ev[1], ev[2], ev[3] if len(ev) > 3 else ev[2]
    cw = g.width("0", fs, 500, True)
    if g.wide:
        return [(0, stamp(j), 0), (cw * 15, kind, 0), (cw * 26, proc, 1), (cw * 43, full, 0)]
    return [(0, proc, 1), (cw * 16.4, short, 0)]


def row(g, ev, j, x, y, fs, color, dim, alpha=1.):
    for dx, s, strong in cells(g, ev, j, fs):
        g.text(s, x + dx, y, fs, color, 500, mono=True, alpha=alpha * (1 if strong else dim))


def layout(g, t):
    """Every stream row as (j, event, key index or None, y). Same arithmetic for the visible log and the kernel copy."""
    G = geo(g)
    scroll = RUN * out(t, -.12, B(4), 3)
    rows = []
    push = [out(t, a, a + .3) for a in T_KEY[1:]]
    n = int((G["bottom"] - G["top"]) / G["pitch"]) + 2
    for j in range(int(scroll) - 1, int(scroll) + n + 1):
        y = G["top"] + (j - scroll + .5) * G["pitch"]
        k = j - RUN - SLOT
        if k == 0:
            rows.append((j, KEY[0], 0, y))
            continue
        if k > 0:
            y += sum(push) * G["pitch"]
        rows.append((j + (4 if k > 0 else 0), NOISE[(j * 5 + j // 3) % len(NOISE)], None, y))
    y0 = G["top"] + (RUN + SLOT - scroll + .5) * G["pitch"]
    for i, p in enumerate(push):
        if p > 0:
            rows.append((RUN + SLOT + i + 1, KEY[i + 1], i + 1, y0 + sum(push[:i + 1]) * G["pitch"]))
    return rows


def header(g, right, color, accent, alpha=1.):
    y = 92 if g.wide else 290
    s = 34 if g.wide else 40
    g.rect(g.x0, y - s * .72, s * .72, s * .72, accent, alpha)
    g.text("OpenArmor", g.x0 + s * 1.05, y, s, color, 650, alpha=alpha)
    if right:
        g.text(right, g.x1, y, 28 if g.wide else 34, color, 480, 1, alpha=.62 * alpha)


def headline(g, s, t, a, b, color, accent=None):
    G = geo(g)
    g.words(s, g.cx, G["head"], g.fit(s, G["hs"], g.core), color, t, a, end=b, accent=accent, gap=.055)


# ---- shots ----------------------------------------------------------------
def visible_log(g, t):
    G = geo(g)
    g.fill(BLACK)
    fs, p = G["fs"], G["pitch"]
    dimmed = ph(t, B(3), B(4))
    pad = 24
    with g.clip(0, G["top"], g.W, G["bottom"] - G["top"]):
        for i in range(int((G["bottom"] - G["top"]) / p) + 2):
            g.rect(0, G["top"] + i * p, g.W, 1.5, "#2c2c2c")
        hit = G["top"] + (SLOT + 4.5) * p
        for j, ev, k, y in layout(g, t):
            base = y + fs * .35
            go = WIPE + abs(y - hit) / p * .055
            q = ph(t, go, go + .62)
            if q >= 1:
                continue
            if k is None:
                color, dim, al = GRAY, .7, mix(1, .34, dimmed)
            else:
                color, dim, al = LIME, .95, 1
                bar = out(t, B(3.2) if k == 0 else T_KEY[k], (B(3.2) if k == 0 else T_KEY[k]) + .22)
                col = RED if k == 4 else LIME
                if q == 0:
                    g.rect(g.x0 - pad, y - p / 2 + 3, (g.core + 2 * pad) * bar, p - 6, col)
                    color = INK if bar > .5 else color
                    color = BLACK if k == 4 else color
                else:
                    color = col
            if q == 0:
                row(g, ev, j, g.x0, base, fs, color, dim, al)
                continue
            # The row comes apart into its own characters.
            cw = g.width("0", fs, 500, True)
            for dx, s, strong in cells(g, ev, j, fs):
                for n, ch in enumerate(s):
                    if ch == " ":
                        continue
                    r1, r2, r3 = rnd(j, n, dx), rnd(n, j, dx + 9), rnd(dx, n, j + 4)
                    e = clamp(q * 1.35 - r1 * .35)
                    x = g.x0 + dx + n * cw + e ** 1.7 * (300 + 900 * r2)
                    yy = base + (r3 - .5) * 420 * e ** 1.5
                    with g.group(x, yy, 1 - .5 * e, (r1 - .5) * 260 * e):
                        g.text(ch, 0, 0, fs, color, 500, mono=True, alpha=al * (1 if strong else dim) * (1 - e) ** .8)
    header(g, "Windows event log" if g.wide else "Windows log", PAPER, LIME)
    headline(g, "Someone opens a document.", t, -.12, B(4.7), PAPER)
    headline(g, "The document starts a shell.", t, B(5) - .05, B(8.7), PAPER, {4: LIME})
    headline(g, "The attacker clears the log.", t, B(9) - .05, B(99), PAPER, {2: RED})
    a = out(t, B(13), B(13) + .25)
    if a > 0:
        cy = G["top"] + (min(G["bottom"], 1560) - G["top"]) * .47
        with g.group(g.cx, cy, mix(1.12, 1, a), alpha=a):
            g.rect(-330, -110, 660, 190, BLACK)
            g.text("0 events", 0, 40, 132, PAPER, 600, .5)


def bars(g):
    """Tree node boxes: x, y center, w, h."""
    if g.wide:
        return [(g.x0 + k[4] * 170, 335 + i * 146, g.core - k[4] * 170, 104) for i, k in enumerate(KEY)]
    return [(g.x0 + k[4] * 90, 640 + i * 200, g.core - k[4] * 90, 156) for i, k in enumerate(KEY)]


def kernel(g, t):
    """The same rows in the same slots, printed on the layer beneath."""
    G = geo(g)
    g.fill(LIME)
    fs, p, pad = G["fs"], G["pitch"], 24
    T = B(20)
    leave = [out(t, T + i * .02, T + .34 + i * .02, 3) for i in range(24)]
    keyed = {}
    with g.clip(0, G["top"], g.W, G["bottom"] - G["top"]):
        for j, ev, k, y in layout(g, B(12)):
            if k is not None:
                keyed[k] = (j, ev, y)
                continue
            q = leave[int(clamp((y - G["top"]) / p, 0, 23))]
            if q < 1:
                side = -1 if j % 2 else 1
                g.rect(0, y - p / 2, g.W, 1.5, INK, .22 * (1 - q))
                row(g, ev, j, g.x0 + side * g.W * 1.1 * inn(t, T, T + .36, 2), y + fs * .35, fs, INK, .7, .62)
    tree = bars(g)
    link = [out(t, T + .5 + i * .1, T + .8 + i * .1, 3) for i in range(5)]
    last = out(t, B(25), B(25) + .3)
    # Connectors sit under the nodes.
    parent = [None, 0, 1, 1, 1]
    for i, a in enumerate(parent):
        if a is None or link[i] <= 0:
            continue
        px, py, pw, phh = tree[a]
        x, y, w, h = tree[i]
        sx = px + (62 if g.wide else 44)
        g.poly([(sx, py + phh / 2), (sx, y), (x, y)], INK, 5, 1, link[i])
    for i in range(5):
        j, ev, y0 = keyed[i]
        m = io(t, T + .06 + i * .05, T + .56 + i * .05, 4)
        x, y, w, h = mix((g.x0 - pad, y0, g.core + 2 * pad, p - 6), tree[i], m)
        on = i == 4 and last > 0
        fade = last * .5 if i != 4 else 0
        fillc = blend(INK, PAPER, last) if on else blend(INK, LIME, fade * .8)
        pop = 1 + (.035 * math.sin(math.pi * ph(t, B(25), B(25) + .3)) if on else 0)
        ink = blend(LIME, INK, last) if on else LIME
        # A read passes down the chain, one node per half beat.
        f0 = B(22.5) + i * BEAT / 2
        flash = out(t, f0, f0 + .06) * (1 - ph(t, f0 + .1, f0 + .5)) if m >= 1 else 0
        if flash:
            fillc, ink = blend(fillc, PAPER, flash), INK if flash > .45 else ink
        with g.group(x + w / 2, y, pop):
            g.rect(-w / 2, -h / 2, w, h, fillc)
            if m < .5:
                row(g, ev, j, -w / 2 + pad, fs * .35, fs, ink, .95, 1 - ph(m, .25, .5))
            else:
                al = ph(m, .5, .8)
                verb = ev[2] if g.wide else ev[3]
                if g.wide:
                    g.text(ev[1], -w / 2 + 36, 14, 40, ink, 650, alpha=al)
                    g.text(verb, -w / 2 + 400, 11, 30, ink, 400, mono=True, alpha=al)
                    if w > 1500:
                        g.text(ev[0].lower(), w / 2 - 36, 11, 30, ink, 400, 1, mono=True, alpha=al * .7)
                else:
                    g.text(ev[1], -w / 2 + 34, -12, 46, ink, 650, alpha=al)
                    g.text(verb, -w / 2 + 34, 44, 34, ink, 400, mono=True, alpha=al)
    header(g, "Kernel driver, edrdrv.sys" if g.wide else "Kernel driver", INK, INK)
    headline(g, "OpenArmor kept a copy.", t, B(17), B(19.8), INK)
    headline(g, "Now read it in order.", t, B(20.6), B(24.7), INK)
    headline(g, "Even the cleanup is on record.", t, B(25), B(99), INK)


def code(g, t):
    G = geo(g)
    g.fill(BLACK)
    fs, p = G["fs"], G["pitch"] * (.86 if g.wide else .82)
    at = next(i for i, c in enumerate(CODE) if c[0] == CODE_HIT)
    slot = 5 if g.wide else 7
    pos = mix(6, at - slot, out(t, B(29) - .1, B(32.6), 3))
    num = g.width("0", fs, 400, True) * 6
    lit = out(t, B(33), B(33) + .3)
    extra = 0 if g.wide else 1
    with g.clip(0, G["top"], g.W, G["bottom"] - G["top"]):
        for i in range(max(0, int(pos) - 1), min(len(CODE), int(pos) + 24)):
            n, s = CODE[i]
            y = G["top"] + (i - pos + .5) * p
            hot = i == at
            if i > at:
                y += extra * p * lit
            if hot and lit:
                g.rect(g.x0 - 24, y - p / 2, (g.core + 48) * lit, p * (1 + extra * lit), LIME)
            c, al = (INK, 1) if hot and lit > .4 else (PAPER, mix(.86, .4, lit))
            g.text(str(n), g.x0, y + fs * .35, fs, c, 400, mono=True, alpha=al * .55 if not hot else .7)
            if hot and extra and lit > 0:
                # Vertical frame: wrap the real call over two lines so it can be read whole.
                g.text("PsSetCreateProcessNotifyRoutineEx(", g.x0 + num, y + fs * .35, fs, c, 500, mono=True)
                g.text("  &notifyOnCreateProcess, FALSE);", g.x0 + num, y + p * lit + fs * .35, fs, c, 500, mono=True, alpha=lit)
            elif s.strip():
                g.text(s, g.x0 + num, y + fs * .35, fs, c, 500 if hot else 400, mono=True, alpha=al)
    header(g, "edrdrv/src/procmon.cpp", PAPER, LIME)
    headline(g, "Read every line of the code.", t, B(29) - .06, B(33.9), PAPER, {1: LIME})
    headline(g, "Open source under MIT.", t, B(34.2), B(99), PAPER)


def scene(g, t):
    a, b = B(16), B(16) + .55
    if t < a:
        visible_log(g, t)
    elif t < b:
        # Drop through the floor of the log into the layer below it.
        p = io(t, a, b, 4)
        g.c.save()
        g.c.translate(0, -g.H * p)
        visible_log(g, t)
        g.c.restore()
        g.c.save()
        g.c.translate(0, g.H * (1 - p))
        with g.clip(0, 0, g.W, g.H):
            g.rect(0, 0, g.W, g.H, LIME)
            kernel_fill = g.fill
            g.fill = lambda c: g.rect(0, 0, g.W, g.H, c)
            kernel(g, t)
            g.fill = kernel_fill
        g.c.restore()
    elif t < B(29):
        kernel(g, t)
    elif t < END + .4:
        code(g, t)
    g.endcard(t, END, "techanv.com/openarmor", "See what happened.")


BLUR = [(0, .7, 4), (B(16), B(16) + .55, 4), (B(29), B(29) + .6, 4)]
CUTS = [B(29)]
MUSIC = dict(file="baryon.mp3", start=.17 + 32 * BEAT, db=0, fade_out=1.4, duck=[(B(13), 7, .9), (B(29), 4, .3)])
CUES = [
    (.12, "sweep", -16, 0), (B(3.2), "tick", -14, -.2), (B(5), "thud", -10, 0), (B(6), "tick", -12, .1), (B(7), "tick", -12, .2),
    (B(9), "error", -11, 0), (B(11) - .02, "slam", -9, 0), (B(11.6), "shuffle", -10, .3), (B(12.2), "whoosh", -13, .5),
    (B(16) + .3, "whoosh", -8, 0), (B(17), "thud", -9, 0), (B(20) + .2, "shuffle", -13, 0),
    (B(20) + .6, "key", -12, -.2), (B(21.4), "key", -12, 0), (B(22), "key", -12, .1), (B(22.5), "key", -12, .2),
    (B(25), "chime", -13, .1), (B(29), "sweep", -13, 0), (B(33), "click", -11, 0), (END + .2, "whoosh", -10, 0), (END + .55, "thud", -9, 0),
]
PAGE = dict(
    order=1, name="OpenArmor", title="See what happened on a Windows endpoint.",
    description="OpenArmor is open-source endpoint detection for Windows. It records process, file and registry activity from a kernel driver.",
    poster=B(24.5), poster_tall=B(24.5),
    intro="An attacker who gets onto a machine will often clear the event log on the way out. OpenArmor records activity from a kernel driver, so there is a second account to read.",
    beats=[
        (B(8), "A document starts a shell", "Word opening a file is ordinary. Word starting PowerShell is worth a look, and so is what PowerShell does next."),
        (B(19), "The copy underneath", "The driver, edrdrv.sys, sees process, file and registry events as Windows handles them. Clearing the Security log does not touch that record."),
        (B(27), "The cleanup is an event too", "Running wevtutil starts a process. It lands in the same chain as the document, the script and the Run key."),
    ],
    sections=[
        ("What it is", "OpenArmor is an MIT-licensed fork of OpenEDR for Windows endpoints. A kernel driver collects events and a service, edrsvc.exe, processes them against policies your team can read and edit."),
        ("What it asks of you", "You build it from source with Visual Studio 2022 and the Windows Driver Kit, and the driver has to be signed before Windows will load it normally. We can help you plan a pilot, tune policies and send events to the tools you already run."),
        ("Where to be careful", "No endpoint tool sees everything, and an attacker with full control of a machine can interfere with any software on it. Send records off the endpoint quickly and test your coverage."),
    ],
    links=[("OpenArmor on GitHub", "https://github.com/openarmor/openarmor"), ("The callback shown in the film", "https://github.com/openarmor/openarmor/blob/main/edrav2/iprj/edrdrv/src/procmon.cpp")],
    cta="OpenArmor pilot",
    transcript=["Someone opens a document.", "The document starts a shell.", "The attacker clears the log.", "0 events", "OpenArmor kept a copy.", "Now read it in order.",
                "Even the cleanup is on record.", "Read every line of the code.", "Open source under MIT.", "See what happened. techanv.com/openarmor"],
    note="The event rows are an illustration with example names, not a capture of the OpenArmor console. The code is from procmon.cpp in the public repository.",
)
