import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { ACCENT_PALETTES, FONT_FAMILY, LINE_MUTED, LINE_STROKE, TEXT_PRIMARY } from "../../theme";
import { AccentColor, SubBeatCue } from "../../types";
import { MinhMascot } from "../../components/MinhMascot";

export interface Ep02CustomSceneProps {
  sceneKey: string;
  accentColor: AccentColor;
  subBeats: SubBeatCue[];
  voiceLevel: number;
  width: number;
  height: number;
}

function getBeatFrame(subBeats: SubBeatCue[], action: string, fallback: number): number {
  const found = subBeats.find((s) => s.action === action);
  return found ? found.triggerFrame : fallback;
}

function beatProgress(frame: number, trigger: number, duration = 22): number {
  return interpolate(frame, [trigger, trigger + duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
}

/**
 * 7 Bespoke Story-Choreographed Animated SVG Scenes for Episode 02
 * ("Tập 1/2: Sáng mai tài khoản tự dưng cộng nhầm 50 tỷ — Rút tiền, mua vàng hay khóa app?").
 * 21 word-synced micro-beats, zero jitter, 100% clean unbranded canvas.
 */
export const Ep02CustomScenes: React.FC<Ep02CustomSceneProps> = ({
  sceneKey,
  accentColor,
  subBeats,
  voiceLevel,
  width,
  height,
}) => {
  const frame = useCurrentFrame();
  const pal = ACCENT_PALETTES[accentColor];
  const floatY = Math.sin(frame * 0.048) * 3.5;
  const pulse = 0.84 + 0.16 * Math.sin(frame * 0.075);
  const dashFlow = -(frame * 1.8);

  const renderContent = () => {
    switch (sceneKey) {
      // =========================================================================
      // SCENE 1 (macro_zoom · NO MASCOT): 07:00 Morning Phone -> +50B Balance Surge -> Anonymous Warning
      // =========================================================================
      case "ep02_s1_bank_alert": {
        const bSurge = getBeatFrame(subBeats, "balance_surge", 105);
        const bAnon = getBeatFrame(subBeats, "anon_warning", 225);

        const enterT = beatProgress(frame, 0, 22);
        const surgeT = beatProgress(frame, bSurge, 34);
        const anonT = beatProgress(frame, bAnon, 22);
        const billions = Math.round(interpolate(surgeT, [0, 1], [0, 50]));

        return (
          <g>
            {/* Giant Sleek Smartphone Centerpiece */}
            <g transform={`translate(215, ${(44 + (1 - enterT) * 42).toFixed(2)})`} opacity={enterT}>
              <rect x={0} y={0} width={390} height={545} rx={44} fill="#08101E" stroke={LINE_STROKE} strokeWidth={2.8} />
              <rect x={144} y={18} width={102} height={12} rx={6} fill="#1E293B" />

              {/* Morning Time Display */}
              <text x={195} y={82} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={44} fontWeight={900} fontFamily={FONT_FAMILY}>
                07:00
              </text>
              <text x={195} y={110} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                THỨ HAI · NGÂN HÀNG SỐ
              </text>

              {/* Base Small Balance before Surge */}
              <rect x={28} y={136} width={334} height={74} rx={16} fill="#0E172A" stroke={LINE_MUTED} strokeWidth={1.6} />
              <text x={48} y={165} fill="#94A3B8" fontSize={15} fontWeight={700} fontFamily={FONT_FAMILY}>
                SỐ DƯ TRƯỚC ĐÓ
              </text>
              <text x={48} y={194} fill="#CBD5E1" fontSize={23} fontWeight={900} fontFamily={FONT_FAMILY}>
                8.210.000 đ
              </text>

              {/* Beat 1: Glowing +50,000,000,000 Notification Card sliding smoothly into focus */}
              <g transform={`translate(22, ${(234 + (1 - surgeT) * 28).toFixed(2)})`} opacity={surgeT}>
                <rect x={0} y={0} width={346} height={176} rx={20} fill="#1A0A10" stroke={pal.main} strokeWidth={3} />
                <text x={173} y={38} textAnchor="middle" fill="#FDA4AF" fontSize={18} fontWeight={900} fontFamily={FONT_FAMILY}>
                  BIẾN ĐỘNG SỐ DƯ KHẢ DỤNG
                </text>
                <text x={173} y={96} textAnchor="middle" fill={pal.main} fontSize={48} fontWeight={900} fontFamily={FONT_FAMILY}>
                  +{billions} TỶ ĐỒNG
                </text>
                <line x1={26} y1={120} x2={320} y2={120} stroke="rgba(255,77,90,0.3)" strokeWidth={1.4} />
                <text x={173} y={152} textAnchor="middle" fill="#F8FAFC" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                  +50.000.000.000 đ
                </text>
              </g>

              {/* Bottom Action Buttons */}
              <rect x={30} y={442} width={156} height={58} rx={14} fill="#111C31" stroke={LINE_MUTED} strokeWidth={1.6} />
              <text x={108} y={478} textAnchor="middle" fill="#CBD5E1" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                CHUYỂN TIỀN
              </text>
              <rect x={204} y={442} width={156} height={58} rx={14} fill={pal.bgTint} stroke={pal.main} strokeWidth={2} />
              <text x={282} y={478} textAnchor="middle" fill={pal.soft} fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                KHÓA APP
              </text>
            </g>

            {/* Beat 2: Anonymous Sender Warning Pill at Base */}
            <g transform={`translate(70, ${(616 + (1 - anonT) * 20).toFixed(2)})`} opacity={anonT}>
              <rect x={0} y={0} width={680} height={66} rx={18} fill="#180A10" stroke={pal.main} strokeWidth={2.2} />
              <text x={340} y={40} textAnchor="middle" fill="#FDA4AF" fontSize={19.5} fontWeight={900} fontFamily={FONT_FAMILY}>
                NỘI DUNG CHUYỂN KHOẢN: TRỐNG · KHÔNG RÕ NGUỒN
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 2 (data_cinema · NO MASCOT): 3x Refresh Verified -> 15M vs 50B Towering Stack -> 270 Years Ruler
      // =========================================================================
      case "ep02_s2_270_years": {
        const bCompare = getBeatFrame(subBeats, "salary_compare", 105);
        const bYears = getBeatFrame(subBeats, "years_ruler", 230);

        const refT = beatProgress(frame, 0, 34);
        const compT = beatProgress(frame, bCompare, 34);
        const yearT = beatProgress(frame, bYears, 38);

        const spinDeg = interpolate(refT, [0, 1], [0, 540]);
        const stackH = interpolate(compT, [0, 1], [16, 330]);
        const yearCount = Math.round(interpolate(yearT, [0, 1], [1, 270]));

        return (
          <g>
            {/* Top Status Bar: 3x App Refresh Verified Real Balance */}
            <g transform="translate(88, 56)" opacity={beatProgress(frame, 0, 18)}>
              <rect x={0} y={0} width={644} height={78} rx={18} fill="#091522" stroke="#10B981" strokeWidth={2.2} />
              <g transform={`translate(48, 39) rotate(${spinDeg.toFixed(1)})`}>
                <circle cx={0} cy={0} r={18} fill="none" stroke="#10B981" strokeWidth={3} strokeDasharray="78 32" />
              </g>
              <text x={92} y={36} fill="#6EE7B7" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                ĐĂNG NHẬP LẠI 3 LẦN · SỐ DƯ VẪN NẰM IM
              </text>
              <text x={92} y={62} fill="#94A3B8" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                KHÔNG PHẢI LỖI HIỂN THỊ · TIỀN THẬT TRONG TÀI KHOẢN
              </text>
            </g>

            {/* Beat 1: Salary 15M vs Towering 50B Cash Column */}
            <line x1={88} y1={526} x2={732} y2={526} stroke={LINE_STROKE} strokeWidth={2.2} />

            {/* Left tiny 15M bar */}
            <g opacity={compT}>
              <rect x={156} y={488} width={144} height={38} rx={8} fill="rgba(148,163,184,0.22)" stroke={LINE_STROKE} strokeWidth={2} />
              <text x={228} y={466} textAnchor="middle" fill="#CBD5E1" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                15 TRIỆU / THÁNG
              </text>
              <text x={228} y={558} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                Lương văn phòng
              </text>
            </g>

            {/* Right giant 50B glowing amber tower */}
            <g opacity={compT}>
              <rect
                x={448}
                y={526 - stackH}
                width={204}
                height={stackH}
                rx={14}
                fill={pal.bgTint}
                stroke={pal.main}
                strokeWidth={3}
              />
              {[0, 1, 2, 3, 4, 5, 6, 7].map((i) =>
                i * 38 + 26 < stackH ? (
                  <line
                    key={i}
                    x1={470}
                    y1={526 - stackH + 26 + i * 38}
                    x2={630}
                    y2={526 - stackH + 26 + i * 38}
                    stroke={pal.soft}
                    strokeWidth={2}
                    opacity={0.55}
                  />
                ) : null
              )}
              <text x={550} y={526 - stackH - 18} textAnchor="middle" fill={pal.main} fontSize={36} fontWeight={900} fontFamily={FONT_FAMILY}>
                50 TỶ ĐỒNG
              </text>
              <text x={550} y={558} textAnchor="middle" fill={pal.soft} fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                ≈ 100.000 tờ 500.000đ
              </text>
            </g>

            {/* Beat 2: 270 Years Timeline Bar */}
            <g transform={`translate(88, ${(596 + (1 - yearT) * 24).toFixed(2)})`} opacity={yearT}>
              <rect x={0} y={0} width={644} height={90} rx={18} fill="#141108" stroke={pal.main} strokeWidth={2.4} />
              <text x={32} y={36} fill="#CBD5E1" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                THỜI GIAN LÀM VIỆC KHÔNG ĂN TIÊU ĐỂ CHẠM TỚI:
              </text>
              <rect x={32} y={52} width={410} height={20} rx={10} fill="rgba(148,163,184,0.14)" />
              <rect x={32} y={52} width={410 * yearT} height={20} rx={10} fill={pal.main} />
              <text x={614} y={70} textAnchor="end" fill={pal.soft} fontSize={30} fontWeight={900} fontFamily={FONT_FAMILY}>
                {yearCount} NĂM
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 3 (full_scene · NO MASCOT): 3 Escape Ideas -> Bank Millisecond Forensic Trace Matrix
      // =========================================================================
      case "ep02_s3_trace_matrix": {
        const bTrace = getBeatFrame(subBeats, "forensic_trace", 120);
        const bLock = getBeatFrame(subBeats, "lock_trail", 230);

        const topT = beatProgress(frame, 0, 22);
        const traceT = beatProgress(frame, bTrace, 30);
        const lockT = beatProgress(frame, bLock, 22);
        const scanLineY = 420 + Math.sin(frame * 0.055) * 125;

        const escapes = [
          { title: "CHUYỂN KHOẢN", sub: "Tài khoản khác", x: 60 },
          { title: "MUA VÀNG", sub: "Tẩu tán tài sản", x: 300 },
          { title: "RÚT TIỀN MẶT", sub: "Ra quầy / ATM", x: 540 },
        ];
        const logs = [
          "01 · MÃ GIAO DỊCH LIÊN NGÂN HÀNG (MILI GIÂY)",
          "02 · ĐỊNH DANH CĂN CƯỚC CÔNG DÂN & SINH TRẮC",
          "03 · TOÀN BỘ TÀI KHOẢN TRUNG GIAN NHẬN TIỀN",
          "04 · ĐỊA CHỈ IP THIẾT BỊ & CAMERA QUẦY / ATM",
        ];

        return (
          <g>
            {/* Top 3 Tempting Escape Options */}
            {escapes.map((item, idx) => {
              const p = beatProgress(frame, idx * 8, 18);
              return (
                <g key={item.title} transform={`translate(${item.x}, ${(68 + (1 - p) * 20).toFixed(2)})`} opacity={p}>
                  <rect
                    x={0}
                    y={0}
                    width={220}
                    height={118}
                    rx={18}
                    fill="#0D1322"
                    stroke={lockT > 0.2 ? "#FF4D5A" : "#F59E0B"}
                    strokeWidth={2.4}
                  />
                  <text x={110} y={52} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                    {item.title}
                  </text>
                  <text x={110} y={84} textAnchor="middle" fill="#94A3B8" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                    {item.sub}
                  </text>
                  {/* Red Lock X fading smoothly on Beat 2 */}
                  <g opacity={lockT}>
                    <line x1={18} y1={18} x2={202} y2={100} stroke="#FF4D5A" strokeWidth={4} strokeLinecap="round" opacity={0.75} />
                    <line x1={202} y1={18} x2={18} y2={100} stroke="#FF4D5A" strokeWidth={4} strokeLinecap="round" opacity={0.75} />
                  </g>
                </g>
              );
            })}

            {/* Connecting Red Tracking Beams downward into Bank Core */}
            <g opacity={traceT}>
              {[170, 410, 650].map((cx) => (
                <line
                  key={cx}
                  x1={cx}
                  y1={190}
                  x2={cx}
                  y2={252}
                  stroke="#FF4D5A"
                  strokeWidth={2.6}
                  strokeDasharray="8 8"
                  strokeDashoffset={dashFlow}
                />
              ))}
            </g>

            {/* Beat 1: Forensic Banking Trace Log Panel */}
            <g opacity={traceT} transform={`translate(60, ${(254 + (1 - traceT) * 32).toFixed(2)})`}>
              <rect x={0} y={0} width={700} height={338} rx={22} fill="#09101D" stroke="#FF4D5A" strokeWidth={2.6} />
              <text x={32} y={46} fill="#FDA4AF" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY} letterSpacing="1">
                HỆ THỐNG TRUY VẾT NGÂN HÀNG · REAL-TIME
              </text>
              <line x1={32} y1={66} x2={668} y2={66} stroke={LINE_MUTED} strokeWidth={1.4} />

              {logs.map((row, i) => {
                const rPop = beatProgress(frame, bTrace + i * 10, 16);
                return (
                  <g key={row} transform={`translate(32, ${92 + i * 58})`} opacity={rPop}>
                    <rect x={0} y={0} width={636} height={44} rx={10} fill="rgba(255,77,90,0.09)" stroke="rgba(255,77,90,0.35)" strokeWidth={1.4} />
                    <circle cx={24} cy={22} r={8} fill="#FF4D5A" />
                    <text x={48} y={29} fill={TEXT_PRIMARY} fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                      {row}
                    </text>
                  </g>
                );
              })}
            </g>

            {/* Subtle horizontal crimson radar scanline */}
            {traceT > 0.3 ? (
              <line x1={74} y1={scanLineY} x2={746} y2={scanLineY} stroke="#FF4D5A" strokeWidth={2} opacity={0.38} />
            ) : null}

            {/* Beat 2: Conclusion Pill */}
            <g opacity={lockT} transform={`translate(70, ${(616 + (1 - lockT) * 18).toFixed(2)})`}>
              <rect x={0} y={0} width={680} height={64} rx={32} fill="#1E0A10" stroke="#FF4D5A" strokeWidth={2.4} />
              <text x={340} y={40} textAnchor="middle" fill="#FDA4AF" fontSize={19.5} fontWeight={900} fontFamily={FONT_FAMILY}>
                KHÔNG THỂ BIẾN MẤT · MỌI DÒNG TIỀN ĐỀU LƯU VẾT
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 4 (mascot_in_world): Minh holding phone beside Safe Shield vs Scammer Fake-Return Trap
      // =========================================================================
      case "ep02_s4_scam_trap": {
        const bScam = getBeatFrame(subBeats, "scammer_appear", 115);
        const bBlock = getBeatFrame(subBeats, "block_trap", 230);

        const enterT = beatProgress(frame, 0, 22);
        const scamT = beatProgress(frame, bScam, 26);
        const blockT = beatProgress(frame, bBlock, 22);

        return (
          <g>
            {/* Left Safe Zone: Minh + Cyan Safe Lock Shield */}
            <g transform="translate(26, 210)" opacity={enterT}>
              <MinhMascot pose="hold_phone" accentColor="cyan" scale={0.96} voiceLevel={voiceLevel} />
            </g>

            <g transform={`translate(62, ${(66 + (1 - enterT) * 20).toFixed(2)})`} opacity={enterT}>
              <rect x={0} y={0} width={310} height={116} rx={18} fill="#081822" stroke="#06B6D4" strokeWidth={2.6} />
              <text x={155} y={48} textAnchor="middle" fill="#67E8F9" fontSize={24} fontWeight={900} fontFamily={FONT_FAMILY}>
                ĐỨNG YÊN · KHÔNG TIÊU
              </text>
              <text x={155} y={84} textAnchor="middle" fill="#CBD5E1" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                Giữ nguyên số dư 50 tỷ
              </text>
            </g>

            {/* Beat 1: Scammer Spoofed Caller Node on Right */}
            <g transform={`translate(432, ${(116 + (1 - scamT) * 32).toFixed(2)})`} opacity={scamT}>
              <rect x={0} y={0} width={332} height={272} rx={22} fill="#180A10" stroke="#FF4D5A" strokeWidth={2.6} />
              <circle cx={166} cy={66} r={34} fill="rgba(255,77,90,0.18)" stroke="#FF4D5A" strokeWidth={2.4} />
              <text x={166} y={78} textAnchor="middle" fill="#FF4D5A" fontSize={32} fontWeight={900} fontFamily={FONT_FAMILY}>
                ?
              </text>
              <text x={166} y={136} textAnchor="middle" fill="#FDA4AF" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                GIẢ DANH NGƯỜI GỬI
              </text>
              <rect x={24} y={158} width={284} height={88} rx={14} fill="#0D080C" stroke="rgba(255,77,90,0.45)" strokeWidth={1.6} />
              <text x={166} y={194} textAnchor="middle" fill="#F8FAFC" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                “Chuyển trả giúp mình vào
              </text>
              <text x={166} y={222} textAnchor="middle" fill="#FF4D5A" fontSize={18} fontWeight={900} fontFamily={FONT_FAMILY}>
                số tài khoản lạ này nhé!”
              </text>
            </g>

            {/* Dashed red bait arrow from scammer to Minh */}
            <path
              d="M428 296 L248 296"
              fill="none"
              stroke="#FF4D5A"
              strokeWidth={3}
              strokeDasharray="10 8"
              strokeDashoffset={dashFlow}
              opacity={scamT}
            />

            {/* Beat 2: Warning Shield Blocking the Scam Route */}
            <g transform={`translate(284, ${(468 + (1 - blockT) * 24).toFixed(2)})`} opacity={blockT}>
              <rect x={0} y={0} width={480} height={154} rx={20} fill="#140910" stroke="#FF4D5A" strokeWidth={2.8} />
              <text x={240} y={52} textAnchor="middle" fill="#FF4D5A" fontSize={26} fontWeight={900} fontFamily={FONT_FAMILY}>
                CẢNH BÁO: BẪY CHUYỂN NHẦM!
              </text>
              <text x={240} y={94} textAnchor="middle" fill="#CBD5E1" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                Tuyệt đối không tự chuyển trả
              </text>
              <text x={240} y={124} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                sang tài khoản bên thứ ba gọi tới
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 5 (split_reveal · NO MASCOT): Self-Transfer Risk (X) vs Official Bank Counter Protocol (✓)
      // =========================================================================
      case "ep02_s5_bank_counter": {
        const bBranch = getBeatFrame(subBeats, "bank_branch", 110);
        const bStamp = getBeatFrame(subBeats, "official_stamp", 230);

        const leftT = beatProgress(frame, 0, 22);
        const rightT = beatProgress(frame, bBranch, 26);
        const stampT = beatProgress(frame, bStamp, 22);

        return (
          <g>
            {/* Left Split: Risky Self-Transfer (Red X) */}
            <g transform={`translate(${(54 - (1 - leftT) * 60).toFixed(2)}, 86)`} opacity={leftT}>
              <rect x={0} y={0} width={332} height={412} rx={24} fill="#140910" stroke="#FF4D5A" strokeWidth={2.6} />
              <circle cx={166} cy={86} r={42} fill="rgba(255,77,90,0.16)" stroke="#FF4D5A" strokeWidth={3} />
              <path d="M148 68 L184 104 M184 68 L148 104" stroke="#FF4D5A" strokeWidth={5} strokeLinecap="round" />
              <text x={166} y={178} textAnchor="middle" fill="#FDA4AF" fontSize={25} fontWeight={900} fontFamily={FONT_FAMILY}>
                TỰ CHUYỂN TRẢ
              </text>
              <text x={166} y={214} textAnchor="middle" fill="#FF4D5A" fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY}>
                RỦI RO PHÁP LÝ CAO
              </text>
              <line x1={34} y1={244} x2={298} y2={244} stroke="rgba(255,77,90,0.3)" strokeWidth={1.4} />
              <text x={166} y={290} textAnchor="middle" fill="#CBD5E1" fontSize={16.5} fontWeight={700} fontFamily={FONT_FAMILY}>
                • Dễ dính bẫy vay tín dụng đen
              </text>
              <text x={166} y={332} textAnchor="middle" fill="#CBD5E1" fontSize={16.5} fontWeight={700} fontFamily={FONT_FAMILY}>
                • Mất chứng từ hoàn trả chuẩn
              </text>
              <text x={166} y={374} textAnchor="middle" fill="#CBD5E1" fontSize={16.5} fontWeight={700} fontFamily={FONT_FAMILY}>
                • Không xác minh được chủ tiền
              </text>
            </g>

            {/* Right Split: Official Bank Branch Counter (Emerald Check) */}
            <g transform={`translate(${(434 + (1 - rightT) * 60).toFixed(2)}, 86)`} opacity={rightT}>
              <rect x={0} y={0} width={332} height={412} rx={24} fill="#071C19" stroke="#10B981" strokeWidth={3} />
              <circle cx={166} cy={86} r={42} fill="rgba(16,185,129,0.18)" stroke="#10B981" strokeWidth={3} />
              <path d="M145 86 L160 102 L189 70" fill="none" stroke="#10B981" strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round" />
              <text x={166} y={178} textAnchor="middle" fill="#6EE7B7" fontSize={25} fontWeight={900} fontFamily={FONT_FAMILY}>
                RA QUẦY NGÂN HÀNG
              </text>
              <text x={166} y={214} textAnchor="middle" fill="#10B981" fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY}>
                CHUẨN PHÁP LÝ 100%
              </text>
              <line x1={34} y1={244} x2={298} y2={244} stroke="rgba(16,185,129,0.35)" strokeWidth={1.4} />
              <text x={166} y={290} textAnchor="middle" fill="#F8FAFC" fontSize={16.5} fontWeight={700} fontFamily={FONT_FAMILY}>
                • Mang CCCD ra trực tiếp chi nhánh
              </text>
              <text x={166} y={332} textAnchor="middle" fill="#F8FAFC" fontSize={16.5} fontWeight={700} fontFamily={FONT_FAMILY}>
                • Lập biên bản tra soát chính thức
              </text>
              <text x={166} y={374} textAnchor="middle" fill="#F8FAFC" fontSize={16.5} fontWeight={700} fontFamily={FONT_FAMILY}>
                • Chỉ hoàn qua hệ thống ngân hàng
              </text>
            </g>

            {/* Bottom Emerald Stamp Banner */}
            <g transform={`translate(76, ${(548 + (1 - stampT) * 24).toFixed(2)})`} opacity={stampT}>
              <rect x={0} y={0} width={668} height={96} rx={20} fill="#08221D" stroke="#10B981" strokeWidth={2.8} />
              <text x={334} y={42} textAnchor="middle" fill="#6EE7B7" fontSize={25} fontWeight={900} fontFamily={FONT_FAMILY}>
                NGUYÊN TẮC VÀNG: CHỈ HOÀN TIỀN TẠI QUẦY
              </text>
              <text x={334} y={74} textAnchor="middle" fill="#CBD5E1" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                Bảo vệ 100% bản thân trước mọi kịch bản lừa đảo & tranh chấp
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 6 (mascot_in_world · dramatic_punch): 09:14 Clock + Ringing Unknown Call + -5B Receipt Cliffhanger!
      // =========================================================================
      case "ep02_s6_0914_cliffhanger": {
        const bRing = getBeatFrame(subBeats, "crash_chart", 105); // triggers CameraStage micro-shake!
        const bFiveB = getBeatFrame(subBeats, "five_billion_sent", 215);

        const clockT = beatProgress(frame, 0, 24);
        const ringT = beatProgress(frame, bRing, 24);
        const receiptT = beatProgress(frame, bFiveB, 24);
        const minuteAngle = interpolate(clockT, [0, 1], [-30, 84]); // sweeps smoothly to :14!
        const rippleR = 64 + ((frame * 1.4) % 58);
        const rippleOp = (1 - ((frame * 1.4) % 58) / 58) * ringT * 0.65;

        return (
          <g>
            {/* Top Wall Panel: Analog Clock 09:14 on Left + Incoming Unknown Call on Right */}
            <rect x={54} y={50} width={712} height={334} rx={24} fill="#11080E" stroke="#FF4D5A" strokeWidth={2.6} />

            {/* Left Analog Clock sweeping smoothly to 09:14 */}
            <g transform="translate(216, 206)" opacity={clockT}>
              <circle cx={0} cy={0} r={104} fill="#080E1B" stroke={LINE_STROKE} strokeWidth={2.6} />
              <circle cx={0} cy={0} r={90} fill="none" stroke={LINE_MUTED} strokeWidth={1.4} strokeDasharray="4 10" />
              {/* Hour hand pointing ~9 */}
              <line x1={0} y1={0} x2={-54} y2={-6} stroke={TEXT_PRIMARY} strokeWidth={6} strokeLinecap="round" />
              {/* Minute hand sweeping to :14 */}
              <g transform={`rotate(${minuteAngle.toFixed(1)})`}>
                <line x1={0} y1={0} x2={0} y2={-72} stroke="#FF4D5A" strokeWidth={4.5} strokeLinecap="round" />
              </g>
              <circle cx={0} cy={0} r={7} fill="#FF4D5A" />
              <text x={0} y={142} textAnchor="middle" fill="#FF4D5A" fontSize={30} fontWeight={900} fontFamily={FONT_FAMILY}>
                09:14 SÁNG
              </text>
            </g>

            {/* Right Incoming Unknown Call with smooth expanding ripple */}
            <g transform="translate(546, 206)" opacity={ringT}>
              <circle cx={0} cy={0} r={rippleR} fill="none" stroke="#FF4D5A" strokeWidth={2.6} opacity={rippleOp} />
              <circle cx={0} cy={0} r={62} fill="#1D0B12" stroke="#FF4D5A" strokeWidth={3} />
              <text x={0} y={12} textAnchor="middle" fill="#FF4D5A" fontSize={38} fontWeight={900} fontFamily={FONT_FAMILY}>
                ☎
              </text>
              <text x={0} y={102} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={24} fontWeight={900} fontFamily={FONT_FAMILY}>
                SỐ LẠ ĐANG GỌI...
              </text>
              <text x={0} y={132} textAnchor="middle" fill="#FDA4AF" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                CUỘC GỌI ĐẦU TIÊN
              </text>
            </g>

            {/* Minh behind desk looking shocked with phone */}
            <g transform="translate(72, 366)">
              <MinhMascot
                pose="hold_phone"
                accentColor="red"
                scale={0.96}
                voiceLevel={voiceLevel}
                cropDesk={true}
              />
            </g>

            {/* Foreground Desk + Red -5 Billion Transfer Receipt Sliding Up */}
            <rect x={48} y={554} width={724} height={154} rx={18} fill="#0D1526" stroke={LINE_STROKE} strokeWidth={2.2} />

            <g transform={`translate(284, ${(574 + (1 - receiptT) * 26).toFixed(2)})`} opacity={receiptT}>
              <rect x={0} y={0} width={456} height={114} rx={16} fill="#1C0910" stroke="#FF4D5A" strokeWidth={2.8} />
              <text x={228} y={36} textAnchor="middle" fill="#FDA4AF" fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY}>
                09:11 · LỆNH CHUYỂN THỬ 3 PHÚT TRƯỚC
              </text>
              <text x={228} y={84} textAnchor="middle" fill="#FF4D5A" fontSize={38} fontWeight={900} fontFamily={FONT_FAMILY}>
                -5.000.000.000 đ
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 7 (mascot_in_world): 3-Way Choice Poll (1 / 2 / 3) + Minh Inviting Vote for Part 2/2
      // =========================================================================
      case "ep02_s7_3way_poll": {
        const bOpt23 = getBeatFrame(subBeats, "show_opts_23", 86);
        const bPart2 = getBeatFrame(subBeats, "invite_part2", 185);

        const p1 = beatProgress(frame, 0, 22);
        const p2 = beatProgress(frame, bOpt23, 22);
        const p3 = beatProgress(frame, bOpt23 + 10, 22);
        const pCta = beatProgress(frame, bPart2, 22);

        const glow1 = pCta * (0.5 + 0.5 * Math.sin(frame * 0.08));
        const glow2 = pCta * (0.5 + 0.5 * Math.sin(frame * 0.08 - 2.1));
        const glow3 = pCta * (0.5 + 0.5 * Math.sin(frame * 0.08 - 4.2));

        const opts = [
          { num: "1", title: "BÁO QUẦY NGAY", color: "#10B981", bg: "rgba(16,185,129,0.16)", pop: p1, glow: glow1, y: 62 },
          { num: "2", title: "ĐỂ IM CHỜ NGÂN HÀNG", color: "#06B6D4", bg: "rgba(6,182,212,0.16)", pop: p2, glow: glow2, y: 162 },
          { num: "3", title: "THỬ CHUYỂN TRƯỚC", color: "#FF4D5A", bg: "rgba(255,77,90,0.16)", pop: p3, glow: glow3, y: 262 },
        ];

        return (
          <g>
            {opts.map((o) => (
              <g key={o.num} transform={`translate(${(68 - (1 - o.pop) * 60).toFixed(2)}, ${o.y})`} opacity={o.pop}>
                <rect x={0} y={0} width={684} height={82} rx={18} fill="#0A1322" stroke={LINE_STROKE} strokeWidth={2} />
                <rect x={0} y={0} width={684} height={82} rx={18} fill={o.bg} stroke={o.color} strokeWidth={3} opacity={0.35 + o.glow * 0.65} />
                <circle cx={52} cy={41} r={24} fill={o.bg} stroke={o.color} strokeWidth={2.4} />
                <text x={52} y={50} textAnchor="middle" fill={o.color} fontSize={26} fontWeight={900} fontFamily={FONT_FAMILY}>
                  {o.num}
                </text>
                <text x={102} y={50} fill={TEXT_PRIMARY} fontSize={26} fontWeight={900} fontFamily={FONT_FAMILY}>
                  {o.title}
                </text>
              </g>
            ))}

            {/* Minh below inviting comment for Part 2/2 */}
            <g transform={`translate(76, ${(392 + (1 - p1) * 24).toFixed(2)})`} opacity={p1}>
              <MinhMascot pose="cta_invite" accentColor="amber" scale={0.96} voiceLevel={voiceLevel} />
            </g>

            <g transform={`translate(300, ${(438 + (1 - pCta) * 22).toFixed(2)})`} opacity={0.35 + 0.65 * pCta}>
              <rect x={0} y={0} width={456} height={154} rx={22} fill="#141108" stroke={pal.main} strokeWidth={2.8} />
              <text x={228} y={54} textAnchor="middle" fill={pal.soft} fontSize={26} fontWeight={900} fontFamily={FONT_FAMILY}>
                BÌNH LUẬN SỐ 1, 2 HOẶC 3
              </text>
              <text x={228} y={96} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={20} fontWeight={700} fontFamily={FONT_FAMILY}>
                Bấm Follow kênh để xem tiếp
              </text>
              <text x={228} y={128} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                Tập 2/2: Điều gì xảy ra sau cú chuyển 5 tỷ?
              </text>
            </g>
          </g>
        );
      }

      default:
        return null;
    }
  };

  return (
    <div style={{ width, height, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <svg
        width={width}
        height={height}
        viewBox="0 0 820 720"
        preserveAspectRatio="xMidYMid meet"
        style={{ overflow: "visible" }}
      >
        {renderContent()}
      </svg>
    </div>
  );
};
