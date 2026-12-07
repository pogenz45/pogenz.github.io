import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { ACCENT_PALETTES, FONT_FAMILY, LINE_MUTED, LINE_STROKE, TEXT_PRIMARY } from "../../theme";
import { AccentColor, SubBeatCue } from "../../types";
import { MinhMascot } from "../../components/MinhMascot";

export interface CustomSceneProps {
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
 * 7 Bespoke Story-Choreographed Animated SVG Scenes for Episode 01
 * ("Tại sao tỷ phú chỉ nhận lương 1 đô la? — Buy, Borrow, Die").
 * 21 word-synced micro-beats (~4.5s/visual event), zero repeated box templates!
 */
export const Ep01CustomScenes: React.FC<CustomSceneProps> = ({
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
  // Continuous unbounded dash offset -> ZERO modulo wrap jump on any strokeDasharray period!
  const dashFlow = -(frame * 1.8);

  const renderContent = () => {
    switch (sceneKey) {
      // =========================================================================
      // SCENE 1 (macro_zoom · NO MASCOT): Giant $1 Paycheck -> Golden Pen Signs -> Billionaire Skyline Rises
      // =========================================================================
      case "ep01_s1_check_1_dollar": {
        const bSign = getBeatFrame(subBeats, "sign_check", 90);
        const bWealth = getBeatFrame(subBeats, "wealth_tower", 215);

        const enter = beatProgress(frame, 0, 20);
        const signT = beatProgress(frame, bSign, 36);
        const wealthT = beatProgress(frame, bWealth, 32);

        const checkShiftY = interpolate(wealthT, [0, 1], [0, 138]);
        const checkScale = interpolate(wealthT, [0, 1], [1, 0.84]);
        const sigDash = interpolate(signT, [0, 1], [220, 0]);
        const penX = interpolate(signT, [0, 1], [475, 650]);
        const penY = 398 + Math.sin(signT * Math.PI * 4) * 5.5;
        const penOpacity =
          interpolate(signT, [0, 0.12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) *
          interpolate(signT, [0.85, 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        const billionCount = Math.round(interpolate(wealthT, [0, 1], [1, 100]));

        const founders = ["STEVE JOBS", "MARK ZUCKERBERG", "LARRY PAGE"];

        return (
          <g>
            {/* Beat 2 backdrop: Rising golden billionaire skyline & jet behind paycheck */}
            <g opacity={wealthT} transform={`translate(0, ${interpolate(wealthT, [0, 1], [70, 0])})`}>
              <polygon points="180,35 640,35 760,420 60,420" fill={pal.bgTint} opacity={0.42 * pulse} />
              {[
                { x: 110, w: 76, h: 175 },
                { x: 205, w: 92, h: 245 },
                { x: 320, w: 112, h: 300 },
                { x: 454, w: 88, h: 220 },
                { x: 564, w: 82, h: 165 },
              ].map((b, i) => {
                const bh = b.h * wealthT;
                return (
                  <g key={i}>
                    <rect
                      x={b.x}
                      y={420 - bh}
                      width={b.w}
                      height={bh}
                      rx={6}
                      fill="#0B1325"
                      stroke={i === 2 ? pal.main : LINE_STROKE}
                      strokeWidth={i === 2 ? 2.6 : 1.7}
                    />
                    {[0, 1, 2, 3].map((r) =>
                      r * 42 + 24 < bh ? (
                        <rect
                          key={r}
                          x={b.x + 14}
                          y={420 - bh + 22 + r * 42}
                          width={b.w - 28}
                          height={12}
                          rx={3}
                          fill={i === 2 && r < 2 ? pal.main : "rgba(148,163,184,0.2)"}
                        />
                      ) : null
                    )}
                  </g>
                );
              })}
              {/* Sleek golden private jet soaring above */}
              <g transform={`translate(${interpolate(wealthT, [0, 1], [540, 585])}, ${95 + floatY})`}>
                <path
                  d="M0 24 L68 18 L104 4 L114 8 L88 22 L130 22 L140 14 L146 16 L136 28 L88 30 L106 44 L94 46 L66 30 L8 30 Z"
                  fill={pal.bgTint}
                  stroke={pal.main}
                  strokeWidth={2.4}
                />
              </g>
              {/* Glowing net worth counter */}
              <rect x={235} y={48} width={350} height={64} rx={16} fill="#081020" stroke={pal.main} strokeWidth={2.6} />
              <text x={410} y={89} textAnchor="middle" fill={pal.soft} fontSize={31} fontWeight={900} fontFamily={FONT_FAMILY}>
                TÀI SẢN: ${billionCount} TỶ+
              </text>
            </g>

            {/* Beat 0: Founders Name Pills */}
            <g opacity={interpolate(wealthT, [0, 0.5], [1, 0], { extrapolateRight: "clamp" })}>
              {founders.map((name, idx) => {
                const pillPop = beatProgress(frame, idx * 10, 18);
                return (
                  <g
                    key={name}
                    transform={`translate(${65 + idx * 238}, ${108 + (1 - pillPop) * 18})`}
                    opacity={pillPop}
                  >
                    <rect
                      x={0}
                      y={0}
                      width={220}
                      height={46}
                      rx={23}
                      fill="#0B1325"
                      stroke={idx === 0 ? pal.main : LINE_MUTED}
                      strokeWidth={1.8}
                    />
                    <text x={110} y={29} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                      {name}
                    </text>
                  </g>
                );
              })}
            </g>

            {/* Hero Paycheck Card (centered, full width, tilts/shifts down smoothly on Beat 2) */}
            <g
              transform={`translate(410, ${345 + checkShiftY + (1 - enter) * 40}) scale(${checkScale}) translate(-410, -345)`}
              opacity={enter}
            >
              <rect
                x={62}
                y={192}
                width={696}
                height={310}
                rx={24}
                fill="#0A1222"
                stroke={signT > 0.1 ? pal.main : LINE_STROKE}
                strokeWidth={3}
              />
              {/* Check inner decorative micro-grid lines */}
              <line x1={96} y1={258} x2={724} y2={258} stroke={LINE_MUTED} strokeWidth={1.4} />
              <text x={98} y={238} fill="#94A3B8" fontSize={20} fontWeight={700} fontFamily={FONT_FAMILY} letterSpacing="2">
                PHIẾU LƯƠNG CEO · NĂM TÀI CHÍNH
              </text>
              <text x={722} y={238} textAnchor="end" fill={pal.soft} fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                NO. 0001
              </text>

              {/* Giant $1.00 Amount Box */}
              <rect
                x={98}
                y={284}
                width={318}
                height={128}
                rx={16}
                fill={signT > 0.05 ? pal.bgTint : "rgba(15,23,42,0.7)"}
                stroke={signT > 0.05 ? pal.main : LINE_MUTED}
                strokeWidth={2.6}
              />
              <text
                x={257}
                y={364}
                textAnchor="middle"
                fill={signT > 0.05 ? pal.main : TEXT_PRIMARY}
                fontSize={72}
                fontWeight={900}
                fontFamily={FONT_FAMILY}
              >
                $1.00
              </text>
              <text x={257} y={398} textAnchor="middle" fill="#CBD5E1" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                MỘT ĐÔ LA / NĂM
              </text>

              {/* Right side of paycheck: animated signature line */}
              <text x={460} y={316} fill="#94A3B8" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                THUẾ THU NHẬP LƯƠNG:
              </text>
              <text x={460} y={352} fill="#10B981" fontSize={32} fontWeight={900} fontFamily={FONT_FAMILY}>
                0% ($0)
              </text>
              <line x1={460} y1={422} x2={710} y2={422} stroke={LINE_MUTED} strokeWidth={1.8} />
              <text x={460} y={452} fill="#64748B" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                CHỮ KÝ XÁC NHẬN
              </text>

              {/* Animated drawn signature */}
              <path
                d="M476 410 C498 372, 514 416, 536 392 C558 368, 574 416, 602 388 C622 370, 642 406, 678 394"
                fill="none"
                stroke={pal.soft}
                strokeWidth={4}
                strokeLinecap="round"
                strokeDasharray={220}
                strokeDashoffset={sigDash}
              />

              {/* Animated golden fountain pen smoothly fading in/out while signing */}
              {penOpacity > 0.01 ? (
                <g transform={`translate(${penX.toFixed(2)}, ${penY.toFixed(2)}) rotate(-32)`} opacity={penOpacity}>
                  <polygon points="0,0 14,-6 62,-6 62,6 14,6" fill={pal.main} stroke="#060911" strokeWidth={1.5} />
                  <circle cx={0} cy={0} r={4} fill="#FFFFFF" />
                </g>
              ) : null}
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 2 (split_reveal · NO MASCOT): $100M Stack -> Laser Scissor Slices -37% -> Panic Sell Chart
      // =========================================================================
      case "ep01_s2_tax_scissors": {
        const bSlice = getBeatFrame(subBeats, "slice_tax", 96);
        const bCrash = getBeatFrame(subBeats, "market_panic", 230);

        const buildT = beatProgress(frame, 0, 32);
        const sliceT = beatProgress(frame, bSlice, 28);
        const dropT = beatProgress(frame, bSlice + 14, 34);
        const crashT = beatProgress(frame, bCrash, 36);

        const dollarVal = Math.round(interpolate(buildT, [0, 1], [0, 100]));
        const laserX = interpolate(sliceT, [0, 1], [40, 780]);
        const detachedY = interpolate(dropT, [0, 1], [0, -18]);
        const detachedX = interpolate(dropT, [0, 1], [0, 56]);
        const detachedRot = interpolate(dropT, [0, 1], [0, 12]);
        const topPanelShiftY = interpolate(crashT, [0, 1], [0, -56]);

        const candles = [
          { x: 110, o: 28, c: 42, red: false },
          { x: 175, o: 42, c: 56, red: false },
          { x: 240, o: 54, c: 22, red: true },
          { x: 305, o: 24, c: -18, red: true },
          { x: 370, o: -16, c: -54, red: true },
          { x: 435, o: -52, c: -96, red: true },
          { x: 500, o: -94, c: -130, red: true },
        ];

        return (
          <g>
            {/* Upper Half: $100M Salary Stack + Physical Tax Slicing */}
            <g transform={`translate(0, ${topPanelShiftY})`}>
              {/* Bottom 6 blocks (Remaining 63%) with smooth staggered fade-in */}
              <g transform="translate(120, 224)">
                {[0, 1, 2, 3, 4, 5].map((i) => {
                  const y = 216 - i * 32;
                  const blockVis = beatProgress(frame, i * 3, 12);
                  return (
                    <rect
                      key={i}
                      x={0}
                      y={y}
                      width={210}
                      height={24}
                      rx={6}
                      fill="rgba(148,163,184,0.16)"
                      stroke={LINE_STROKE}
                      strokeWidth={2}
                      opacity={blockVis}
                    />
                  );
                })}
                <text x={105} y={272} textAnchor="middle" fill="#CBD5E1" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                  LƯƠNG: ${dollarVal} TRIỆU
                </text>
              </g>

              {/* Top 4 blocks (The 37% slice that smoothly detaches into Tax Chute!) */}
              <g
                transform={`translate(${(120 + detachedX).toFixed(2)}, ${(96 + detachedY).toFixed(2)}) rotate(${detachedRot.toFixed(2)} 105 64)`}
              >
                {[0, 1, 2, 3].map((i) => {
                  const topBlockVis = beatProgress(frame, 18 + i * 3, 12);
                  return (
                    <rect
                      key={i}
                      x={0}
                      y={96 - i * 32}
                      width={210}
                      height={24}
                      rx={6}
                      fill={sliceT > 0.15 ? "rgba(255,77,90,0.28)" : "rgba(245,158,11,0.2)"}
                      stroke={sliceT > 0.15 ? "#FF4D5A" : "#F59E0B"}
                      strokeWidth={2.2}
                      opacity={topBlockVis}
                    />
                  );
                })}
                <g transform="translate(22, 22)" opacity={beatProgress(frame, bSlice + 6, 14)}>
                  <rect x={0} y={0} width={166} height={46} rx={10} fill="#1E0A10" stroke="#FF4D5A" strokeWidth={2.4} />
                  <text x={83} y={31} textAnchor="middle" fill="#FF4D5A" fontSize={25} fontWeight={900} fontFamily={FONT_FAMILY}>
                    -$37 TRIỆU
                  </text>
                </g>
              </g>

              {/* Glowing Crimson Laser Slice Beam smoothly fading in & out */}
              {(() => {
                const beamOp =
                  interpolate(sliceT, [0, 0.12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) *
                  interpolate(sliceT, [0.82, 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
                return beamOp > 0.01 ? (
                  <g opacity={beamOp}>
                    <line
                      x1={60}
                      y1={232}
                      x2={laserX}
                      y2={232}
                      stroke="#FF4D5A"
                      strokeWidth={5}
                      strokeLinecap="round"
                    />
                    <circle cx={laserX} cy={232} r={12} fill="#FFFFFF" stroke="#FF4D5A" strokeWidth={4} />
                  </g>
                ) : null;
              })()}

              {/* Right Tax Funnel Card receiving sliced 37% */}
              <g opacity={dropT} transform={`translate(462, ${210 + (1 - dropT) * 20})`}>
                <rect x={0} y={0} width={286} height={164} rx={18} fill="#140910" stroke="#FF4D5A" strokeWidth={2.6} />
                <text x={143} y={48} textAnchor="middle" fill="#FDA4AF" fontSize={20} fontWeight={700} fontFamily={FONT_FAMILY}>
                  THUẾ THU NHẬP CÁ NHÂN
                </text>
                <text x={143} y={108} textAnchor="middle" fill="#FF4D5A" fontSize={54} fontWeight={900} fontFamily={FONT_FAMILY}>
                  -37%
                </text>
                <text x={143} y={142} textAnchor="middle" fill="#94A3B8" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                  BỊ CẮT NGAY KHI NHẬN LƯƠNG
                </text>
              </g>
            </g>

            {/* Beat 2 Lower Split Reveal: Stock Market Panic Sell Crash Chart */}
            <g opacity={crashT} transform={`translate(58, ${446 + (1 - crashT) * 60})`}>
              <rect x={0} y={0} width={704} height={246} rx={20} fill="#0A101D" stroke="#FF4D5A" strokeWidth={2.4} />
              <text x={28} y={42} fill="#FDA4AF" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                NẾU BÁN THẲNG CỔ PHIẾU → THỊ TRƯỜNG HOẢNG LOẠN
              </text>
              <line x1={28} y1={58} x2={676} y2={58} stroke={LINE_MUTED} strokeWidth={1.2} />
              {candles.map((cd, i) => {
                const cPop = beatProgress(frame, bCrash + i * 4, 14);
                const yTop = 108 - Math.max(cd.o, cd.c) * 0.72;
                const h = Math.max(12, Math.abs(cd.o - cd.c) * 0.72) * cPop;
                return (
                  <g key={i} opacity={cPop}>
                    <line
                      x1={cd.x}
                      y1={yTop - 10}
                      x2={cd.x}
                      y2={yTop + h + 12}
                      stroke={cd.red ? "#FF4D5A" : "#10B981"}
                      strokeWidth={2.4}
                    />
                    <rect
                      x={cd.x - 16}
                      y={yTop}
                      width={32}
                      height={h}
                      rx={4}
                      fill={cd.red ? "#FF4D5A" : "#10B981"}
                    />
                  </g>
                );
              })}
              {/* Right Panic Sell Badge */}
              <g transform="translate(546, 108)">
                <rect x={0} y={0} width={132} height={96} rx={14} fill="rgba(255,77,90,0.16)" stroke="#FF4D5A" strokeWidth={2.2} />
                <text x={66} y={44} textAnchor="middle" fill="#FF4D5A" fontSize={30} fontWeight={900} fontFamily={FONT_FAMILY}>
                  -18%
                </text>
                <text x={66} y={76} textAnchor="middle" fill="#FDA4AF" fontSize={15} fontWeight={700} fontFamily={FONT_FAMILY}>
                  BÁN THÁO ↘
                </text>
              </g>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 3 (mascot_in_world): Minh INSIDE glass strategy board -> 3-Step Loop -> Stock->Bank->Cash Flow
      // =========================================================================
      case "ep01_s3_buy_borrow_die": {
        const bLoop = getBeatFrame(subBeats, "draw_3_steps", 92);
        const bFlow = getBeatFrame(subBeats, "collateral_flow", 235);

        const loopT = beatProgress(frame, bLoop, 40);
        const flowT = beatProgress(frame, bFlow, 45);
        const packetT = frame >= bFlow ? ((frame - bFlow) % 72) / 72 : 0;
        const packetX = frame >= bFlow ? interpolate(packetT, [0, 1], [160, 660]) : 160;
        const packetY = 556 - Math.sin(packetT * Math.PI) * 74;
        const packetOpacity =
          frame >= bFlow
            ? interpolate(packetT, [0, 0.14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) *
              interpolate(packetT, [0.84, 1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
            : 0;

        const steps = [
          { num: "01", title: "MUA", sub: "Giữ tài sản tăng giá", x: 264, y: 120 },
          { num: "02", title: "VAY", sub: "Thế chấp lấy tiền mặt", x: 540, y: 120 },
          { num: "03", title: "GIỮ", sub: "Không bán trọn đời", x: 402, y: 274 },
        ];

        return (
          <g>
            {/* Transparent Holographic Glass Strategy Board */}
            <rect
              x={226}
              y={54}
              width={546}
              height={346}
              rx={22}
              fill="rgba(10, 19, 36, 0.85)"
              stroke={pal.border}
              strokeWidth={2.2}
            />
            <text x={256} y={92} fill={pal.soft} fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY} letterSpacing="1.5">
              VÒNG LẶP: BUY · BORROW · DIE
            </text>
            {/* Connecting Orbital Arrows drawn sequentially */}
            <path
              d="M460 158 L536 158 M630 202 L540 282 M392 282 L310 202"
              fill="none"
              stroke={pal.main}
              strokeWidth={2.4}
              strokeDasharray="10 8"
              strokeDashoffset={dashFlow}
              opacity={loopT}
            />
            {steps.map((st, idx) => {
              const sPop = beatProgress(frame, bLoop + idx * 12, 18);
              const stepGlow = 0.5 + 0.5 * Math.sin(frame * 0.08 - idx * 2.1);
              return (
                <g key={st.num} transform={`translate(${st.x}, ${st.y})`} opacity={sPop}>
                  <rect x={0} y={0} width={198} height={92} rx={14} fill="#081020" stroke={LINE_STROKE} strokeWidth={2} />
                  <rect
                    x={0}
                    y={0}
                    width={198}
                    height={92}
                    rx={14}
                    fill="none"
                    stroke={pal.main}
                    strokeWidth={2.6}
                    opacity={stepGlow}
                  />
                  <text x={18} y={36} fill={pal.main} fontSize={23} fontWeight={900} fontFamily={FONT_FAMILY}>
                    {st.num} · {st.title}
                  </text>
                  <text x={18} y={68} fill="#CBD5E1" fontSize={16} fontWeight={400} fontFamily={FONT_FAMILY}>
                    {st.sub}
                  </text>
                </g>
              );
            })}

            {/* Minh Mascot standing INSIDE the strategy room pointing at the board (Audio-Reactive!) */}
            <g transform="translate(8, 128)">
              <MinhMascot pose="point_up" accentColor={accentColor} scale={0.96} voiceLevel={voiceLevel} />
            </g>

            {/* Beat 2 Lower Choreography: Stock Certificate -> Private Bank Vault -> Cash & Yacht */}
            <g opacity={flowT} transform={`translate(0, ${interpolate(flowT, [0, 1], [44, 0])})`}>
              {/* Curved pipeline track */}
              <path
                d="M168 556 Q410 470 652 556"
                fill="none"
                stroke={pal.main}
                strokeWidth={3}
                strokeDasharray="10 8"
                strokeDashoffset={dashFlow}
              />
              {/* Node A: Cổ phiếu */}
              <g transform="translate(64, 512)">
                <rect x={0} y={0} width={174} height={116} rx={16} fill="#0B1325" stroke={LINE_STROKE} strokeWidth={2.2} />
                <text x={87} y={48} textAnchor="middle" fill={pal.soft} fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                  CỔ PHIẾU
                </text>
                <text x={87} y={84} textAnchor="middle" fill="#94A3B8" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                  Tài sản thế chấp
                </text>
              </g>
              {/* Node B: Private Bank center */}
              <g transform="translate(318, 492)">
                <polygon points="92,0 184,38 0,38" fill="#0F1C33" stroke={pal.main} strokeWidth={2.4} />
                <rect x={12} y={38} width={160} height={96} rx={8} fill="#091324" stroke={pal.main} strokeWidth={2.4} />
                <text x={92} y={82} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY}>
                  NGÂN HÀNG
                </text>
                <text x={92} y={110} textAnchor="middle" fill={pal.soft} fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                  TƯ NHÂN
                </text>
              </g>
              {/* Node C: Tiền mặt 0% thuế */}
              <g transform="translate(582, 512)">
                <rect x={0} y={0} width={178} height={116} rx={16} fill="#071C19" stroke="#10B981" strokeWidth={2.6} />
                <text x={89} y={48} textAnchor="middle" fill="#10B981" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                  TIỀN MẶT $$
                </text>
                <text x={89} y={84} textAnchor="middle" fill="#6EE7B7" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                  Chi tiêu 0% thuế
                </text>
              </g>
              {/* Moving luminous packet smoothly fading at track endpoints */}
              {packetOpacity > 0.01 ? (
                <g transform={`translate(${packetX.toFixed(2)}, ${packetY.toFixed(2)})`} opacity={packetOpacity}>
                  <circle cx={0} cy={0} r={16} fill={packetT > 0.5 ? "rgba(16,185,129,0.35)" : pal.glow} />
                  <circle cx={0} cy={0} r={8} fill={packetT > 0.5 ? "#10B981" : pal.main} />
                </g>
              ) : null}
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 4 (split_reveal · NO MASCOT): Mechanical Tax Balance Scale + 9x Cheaper Rate Bars
      // =========================================================================
      case "ep01_s4_loan_vs_income": {
        const bShield = getBeatFrame(subBeats, "shield_zero_tax", 105);
        const bRate = getBeatFrame(subBeats, "rate_compare", 215);

        const enterT = beatProgress(frame, 0, 26);
        const shieldT = beatProgress(frame, bShield, 28);
        const rateT = beatProgress(frame, bRate, 32);

        // Mechanical scale tilts left (-11 deg) when Tax drops, then swings proudly right (+6 deg) when 0% Shield activates!
        const beamAngle =
          interpolate(enterT, [0, 1], [0, -11]) + interpolate(shieldT, [0, 1], [0, 16]);

        return (
          <g>
            {/* Mechanical Balance Scale Centerpiece */}
            <g transform="translate(410, 232)">
              {/* Fulcrum pillar */}
              <polygon points="0,-16 26,162 -26,162" fill="#0B1325" stroke={LINE_STROKE} strokeWidth={2.2} />
              <rect x={-96} y={162} width={192} height={18} rx={9} fill="#1E293B" stroke={LINE_STROKE} strokeWidth={1.8} />

              {/* Rotating Scale Beam */}
              <g transform={`rotate(${beamAngle.toFixed(2)})`}>
                <line x1={-258} y1={0} x2={258} y2={0} stroke={TEXT_PRIMARY} strokeWidth={5} strokeLinecap="round" />
                <circle cx={0} cy={0} r={13} fill={pal.main} />

                {/* Left Pan: THU NHẬP (Heavy Red Tax Penalty) */}
                <g transform={`translate(-235, 16) rotate(${(-beamAngle).toFixed(2)})`}>
                  <line x1={0} y1={-16} x2={-58} y2={70} stroke={LINE_MUTED} strokeWidth={2} />
                  <line x1={0} y1={-16} x2={58} y2={70} stroke={LINE_MUTED} strokeWidth={2} />
                  <rect x={-106} y={70} width={212} height={106} rx={16} fill="#180A10" stroke="#FF4D5A" strokeWidth={2.6} />
                  <text x={0} y={108} textAnchor="middle" fill="#FDA4AF" fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY}>
                    TIỀN LƯƠNG / BÁN
                  </text>
                  <text x={0} y={152} textAnchor="middle" fill="#FF4D5A" fontSize={36} fontWeight={900} fontFamily={FONT_FAMILY}>
                    -37% THUẾ
                  </text>
                </g>

                {/* Right Pan: TIỀN VAY (Emerald 0% Shield) */}
                <g transform={`translate(235, 16) rotate(${(-beamAngle).toFixed(2)})`}>
                  <line x1={0} y1={-16} x2={-58} y2={70} stroke={LINE_MUTED} strokeWidth={2} />
                  <line x1={0} y1={-16} x2={58} y2={70} stroke={LINE_MUTED} strokeWidth={2} />
                  <rect
                    x={-106}
                    y={70}
                    width={212}
                    height={106}
                    rx={16}
                    fill={shieldT > 0.1 ? "#071E19" : "#0A1120"}
                    stroke={shieldT > 0.1 ? "#10B981" : LINE_STROKE}
                    strokeWidth={2.8}
                  />
                  <text x={0} y={108} textAnchor="middle" fill="#6EE7B7" fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY}>
                    TIỀN ĐI VAY
                  </text>
                  <text x={0} y={152} textAnchor="middle" fill="#10B981" fontSize={36} fontWeight={900} fontFamily={FONT_FAMILY}>
                    0% THUẾ
                  </text>
                </g>
              </g>
            </g>

            {/* Beat 2 Bottom Deck: 37% Tax vs 4% Private Bank Rate -> 9x Cheaper */}
            <g opacity={rateT} transform={`translate(64, ${466 + (1 - rateT) * 40})`}>
              <rect x={0} y={0} width={692} height={224} rx={20} fill="#0A1222" stroke={pal.border} strokeWidth={2.2} />
              <text x={32} y={44} fill={TEXT_PRIMARY} fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                SO SÁNH CHI PHÍ THỰC TẾ
              </text>

              {/* Row 1: Tax 37% */}
              <text x={32} y={92} fill="#FDA4AF" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                Thuế thu nhập (~37%)
              </text>
              <rect x={280} y={70} width={376} height={28} rx={8} fill="rgba(148,163,184,0.12)" />
              <rect x={280} y={70} width={356 * rateT} height={28} rx={8} fill="#FF4D5A" />

              {/* Row 2: Loan Interest 4% */}
              <text x={32} y={146} fill="#6EE7B7" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                Lãi suất vay tư nhân (~4%)
              </text>
              <rect x={280} y={124} width={376} height={28} rx={8} fill="rgba(148,163,184,0.12)" />
              <rect x={280} y={124} width={52 * rateT} height={28} rx={8} fill="#10B981" />

              <rect x={32} y={170} width={624} height={36} rx={10} fill="rgba(16,185,129,0.14)" stroke="#10B981" strokeWidth={1.6} />
              <text x={344} y={194} textAnchor="middle" fill="#6EE7B7" fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY}>
                CHI PHÍ TIỀN VAY RẺ HƠN NỘP THUẾ GẤP ~9 LẦN
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 5 (data_cinema · NO MASCOT): Live Exponential Asset Curve (+12%) vs Flat Debt (4%) + Rollover Arc
      // =========================================================================
      case "ep01_s5_compound_engine": {
        const bSpread = getBeatFrame(subBeats, "spread_grow", 95);
        const bRoll = getBeatFrame(subBeats, "rollover_arc", 225);

        const axisT = beatProgress(frame, 0, 26);
        const curveT = beatProgress(frame, bSpread, 55);
        const rollT = beatProgress(frame, bRoll, 40);

        const assetDash = interpolate(curveT, [0, 1], [760, 0]);
        const debtDash = interpolate(curveT, [0, 1], [660, 0]);
        const rollDash = interpolate(rollT, [0, 1], [420, 0]);

        return (
          <g>
            {/* Institutional Financial Chart Canvas */}
            <rect x={54} y={64} width={712} height={540} rx={22} fill="#08101E" stroke={LINE_MUTED} strokeWidth={2} />

            {/* Subtle Horizontal Grid Lines */}
            {[0, 1, 2, 3, 4].map((g) => (
              <line
                key={g}
                x1={108}
                y1={140 + g * 92}
                x2={724}
                y2={140 + g * 92}
                stroke="rgba(148,163,184,0.12)"
                strokeWidth={1.2}
                strokeDasharray="6 8"
              />
            ))}

            {/* Axes */}
            <line x1={108} y1={508} x2={724} y2={508} stroke={LINE_STROKE} strokeWidth={2.4} opacity={axisT} />
            <line x1={108} y1={110} x2={108} y2={508} stroke={LINE_STROKE} strokeWidth={2} opacity={axisT} />

            {["N1", "N3", "N5", "N7", "N10"].map((yr, i) => (
              <text key={yr} x={132 + i * 140} y={544} textAnchor="middle" fill="#94A3B8" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                {yr}
              </text>
            ))}

            {/* Glowing Widening Spread Fill between Asset Curve and Debt Line */}
            <path
              d="M116 462 C260 442, 460 326, 704 146 L704 422 L116 462 Z"
              fill="rgba(245,158,11,0.16)"
              opacity={curveT}
            />

            {/* Flat Crimson Debt Interest Curve (~4%/year) */}
            <path
              d="M116 462 Q410 446 704 422"
              fill="none"
              stroke="#FF4D5A"
              strokeWidth={4}
              strokeDasharray="12 8"
              strokeDashoffset={debtDash}
            />

            {/* Soaring Golden Asset Curve (+12%/year) */}
            <path
              d="M116 462 C260 442, 460 326, 704 146"
              fill="none"
              stroke={pal.main}
              strokeWidth={6}
              strokeLinecap="round"
              strokeDasharray={760}
              strokeDashoffset={assetDash}
            />

            {/* Curve End Callout Badges */}
            <g opacity={curveT}>
              <rect x={392} y={88} width={274} height={54} rx={12} fill="#1A1508" stroke={pal.main} strokeWidth={2.2} />
              <text x={529} y={122} textAnchor="middle" fill={pal.soft} fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                CỔ PHIẾU +12%/NĂM ↗
              </text>

              <rect x={476} y={436} width={224} height={46} rx={10} fill="#1B0A10" stroke="#FF4D5A" strokeWidth={2} />
              <text x={588} y={465} textAnchor="middle" fill="#FDA4AF" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                LÃI VAY ~4%/NĂM
              </text>

              <text x={548} y={332} textAnchor="middle" fill="#6EE7B7" fontSize={24} fontWeight={900} fontFamily={FONT_FAMILY}>
                +8% CHÊNH LỆCH RÒNG
              </text>
            </g>

            {/* Beat 2: Debt Rollover Arc (Year 5 -> Year 10) */}
            <g opacity={rollT}>
              <path
                d="M398 358 C448 214, 598 214, 672 288"
                fill="none"
                stroke="#06B6D4"
                strokeWidth={4.5}
                strokeDasharray={420}
                strokeDashoffset={rollDash}
                strokeLinecap="round"
              />
              <rect x={232} y={626} width={356} height={54} rx={27} fill="rgba(6,182,212,0.16)" stroke="#06B6D4" strokeWidth={2.2} />
              <text x={410} y={660} textAnchor="middle" fill="#67E8F9" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                ĐÁO HẠN → VAY KHOẢN MỚI TRẢ CŨ
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 6 (mascot_in_world): Minh AT RISK DESK -> Chart Crashes -55% -> MARGIN CALL Stamp + Risk Meter
      // =========================================================================
      case "ep01_s6_margin_call_trap": {
        const bCrash = getBeatFrame(subBeats, "crash_chart", 112);
        const bStamp = getBeatFrame(subBeats, "margin_stamp", 235);

        const crashT = beatProgress(frame, bCrash, 36);
        const stampT = beatProgress(frame, bStamp, 18);
        const crashDash = interpolate(crashT, [0, 1], [620, 0]);

        return (
          <g>
            {/* Giant Wall Monitor Behind Minh's Desk */}
            <rect
              x={64}
              y={52}
              width={692}
              height={348}
              rx={22}
              fill={crashT > 0.2 ? "#14080E" : "#0A1222"}
              stroke={crashT > 0.2 ? "#FF4D5A" : LINE_STROKE}
              strokeWidth={2.8}
            />
            <text x={96} y={96} fill="#94A3B8" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
              GIÁ TRỊ TÀI SẢN THẾ CHẤP
            </text>

            {/* Red Dashed Margin Call Threshold Line */}
            <line x1={96} y1={288} x2={724} y2={288} stroke="#FF4D5A" strokeWidth={2.4} strokeDasharray="10 8" />
            <text x={720} y={276} textAnchor="end" fill="#FDA4AF" fontSize={17} fontWeight={900} fontFamily={FONT_FAMILY}>
              NGƯỠNG GIẢI CHẤP (MARGIN CALL)
            </text>

            {/* Calm Green Line before Crash */}
            <path d="M104 176 L264 152 L352 164" fill="none" stroke="#10B981" strokeWidth={5} strokeLinecap="round" />

            {/* Violent Crash Line smashing past Threshold */}
            <path
              d="M352 164 L434 218 L516 206 L598 318 L698 356"
              fill="none"
              stroke="#FF4D5A"
              strokeWidth={6}
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeDasharray={620}
              strokeDashoffset={crashDash}
            />
            <text
              x={690}
              y={336}
              textAnchor="end"
              fill="#FF4D5A"
              fontSize={36}
              fontWeight={900}
              fontFamily={FONT_FAMILY}
              opacity={beatProgress(frame, bCrash + 18, 14)}
            >
              -55% ↘
            </text>

            {/* Beat 2: Bold Smoothly Settled Crimson MARGIN CALL Stamp */}
            {stampT > 0.01 ? (
              <g
                transform={`translate(410, 212) scale(${interpolate(stampT, [0, 1], [1.26, 1]).toFixed(4)}) rotate(-8) translate(-220, -46)`}
                opacity={stampT}
              >
                <rect x={0} y={0} width={440} height={92} rx={14} fill="rgba(20,5,10,0.94)" stroke="#FF4D5A" strokeWidth={4.5} />
                <text x={220} y={44} textAnchor="middle" fill="#FF4D5A" fontSize={34} fontWeight={900} fontFamily={FONT_FAMILY}>
                  MARGIN CALL!
                </text>
                <text x={220} y={76} textAnchor="middle" fill="#FDA4AF" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                  NGÂN HÀNG BÁN GIẢI CHẤP TÀI SẢN
                </text>
              </g>
            ) : null}

            {/* Minh Mascot seated/leaning BEHIND sleek risk desk (waist-up in-world!) */}
            <g transform="translate(88, 368)">
              <MinhMascot
                pose={crashT > 0.3 ? "alert" : "lean_desk"}
                accentColor={crashT > 0.3 ? "red" : accentColor}
                scale={0.96}
                voiceLevel={voiceLevel}
                cropDesk={true}
              />
            </g>

            {/* Foreground Sleek Dark Desk Surface + Risk Ratio Comparison */}
            <rect x={48} y={554} width={724} height={154} rx={18} fill="#0D1628" stroke={LINE_STROKE} strokeWidth={2.2} />
            {/* Desk Laptop on left */}
            <polygon points="104,554 228,554 242,526 118,526" fill="#1E293B" stroke={LINE_STROKE} strokeWidth={2} />

            {/* Risk Comparison Bars right on the desk HUD */}
            <g transform="translate(278, 578)">
              <text x={0} y={24} fill="#FDA4AF" fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY}>
                NGƯỜI THƯỜNG (VAY 70%) → CHÁY TÀI KHOẢN
              </text>
              <rect x={0} y={36} width={452} height={18} rx={9} fill="rgba(148,163,184,0.14)" />
              <rect x={0} y={36} width={330} height={18} rx={9} fill="#FF4D5A" />

              <text x={0} y={88} fill="#6EE7B7" fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY}>
                TỶ PHÚ (VAY &lt; 10% TÀI SẢN) → AN TOÀN
              </text>
              <rect x={0} y={100} width={452} height={18} rx={9} fill="rgba(148,163,184,0.14)" />
              <rect x={0} y={100} width={58} height={18} rx={9} fill="#10B981" />
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 7 (mascot_in_world): Left vs Right Debate Cards -> Minh Inviting Vote + Animated Pulse Cursor
      // =========================================================================
      case "ep01_s7_final_poll": {
        const bSide2 = getBeatFrame(subBeats, "show_side_2", 92);
        const bVote = getBeatFrame(subBeats, "invite_vote", 215);

        const s1T = beatProgress(frame, 0, 24);
        const s2T = beatProgress(frame, bSide2, 24);
        const voteT = beatProgress(frame, bVote, 24);
        // Smooth sinusoidal cross-glow between Card 1 and Card 2 (zero binary border flicker!)
        const glow1 = voteT * (0.5 + 0.5 * Math.sin(frame * 0.085));
        const glow2 = voteT * (0.5 - 0.5 * Math.sin(frame * 0.085));

        return (
          <g>
            {/* Card 1 glides in from left */}
            <g transform={`translate(${(54 - (1 - s1T) * 76).toFixed(2)}, 76)`} opacity={s1T}>
              <rect x={0} y={0} width={338} height={244} rx={22} fill="#0A1322" stroke={LINE_STROKE} strokeWidth={2} />
              <rect
                x={0}
                y={0}
                width={338}
                height={244}
                rx={22}
                fill="rgba(16,185,129,0.16)"
                stroke="#10B981"
                strokeWidth={3}
                opacity={glow1}
              />
              <circle cx={169} cy={62} r={30} fill="rgba(16,185,129,0.18)" stroke="#10B981" strokeWidth={2.5} />
              <text x={169} y={73} textAnchor="middle" fill="#6EE7B7" fontSize={32} fontWeight={900} fontFamily={FONT_FAMILY}>
                1
              </text>
              <text x={169} y={142} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={25} fontWeight={900} fontFamily={FONT_FAMILY}>
                QUÁ THÔNG MINH
              </text>
              <text x={169} y={182} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                Đỉnh cao quản trị
              </text>
              <text x={169} y={208} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                dòng tiền hợp pháp
              </text>
            </g>

            {/* Card 2 glides in from right */}
            <g transform={`translate(${(428 + (1 - s2T) * 76).toFixed(2)}, 76)`} opacity={s2T}>
              <rect x={0} y={0} width={338} height={244} rx={22} fill="#0A1322" stroke={LINE_STROKE} strokeWidth={2} />
              <rect
                x={0}
                y={0}
                width={338}
                height={244}
                rx={22}
                fill="rgba(255,77,90,0.16)"
                stroke="#FF4D5A"
                strokeWidth={3}
                opacity={glow2}
              />
              <circle cx={169} cy={62} r={30} fill="rgba(255,77,90,0.18)" stroke="#FF4D5A" strokeWidth={2.5} />
              <text x={169} y={73} textAnchor="middle" fill="#FDA4AF" fontSize={32} fontWeight={900} fontFamily={FONT_FAMILY}>
                2
              </text>
              <text x={169} y={142} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={25} fontWeight={900} fontFamily={FONT_FAMILY}>
                LỖ HỔNG THUẾ
              </text>
              <text x={169} y={182} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                Bất công và cần
              </text>
              <text x={169} y={208} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                luật siết chặt lại
              </text>
            </g>

            {/* Minh Mascot centered below inviting viewers to comment (Audio-Reactive!) */}
            <g transform={`translate(82, ${392 + (1 - s1T) * 30})`}>
              <MinhMascot pose="cta_invite" accentColor={accentColor} scale={0.98} voiceLevel={voiceLevel} />
            </g>

            {/* Interactive CTA Speech Card beside Minh */}
            <g transform={`translate(306, ${436 + (1 - voteT) * 26})`} opacity={0.35 + 0.65 * voteT}>
              <rect x={0} y={0} width={452} height={154} rx={22} fill="#141108" stroke={pal.main} strokeWidth={2.8} />
              <text x={226} y={54} textAnchor="middle" fill={pal.soft} fontSize={26} fontWeight={900} fontFamily={FONT_FAMILY}>
                BÌNH LUẬN SỐ 1 HOẶC 2
              </text>
              <text x={226} y={96} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={20} fontWeight={700} fontFamily={FONT_FAMILY}>
                Bấm Follow kênh để xem tiếp
              </text>
              <text x={226} y={128} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                Phần 2: Cơ chế này ở Việt Nam ra sao?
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
