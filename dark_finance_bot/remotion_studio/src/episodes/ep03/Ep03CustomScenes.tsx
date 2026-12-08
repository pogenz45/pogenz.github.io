import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { ACCENT_PALETTES, FONT_FAMILY, LINE_MUTED, LINE_STROKE, TEXT_PRIMARY } from "../../theme";
import { AccentColor, SubBeatCue } from "../../types";
import { MinhMascot } from "../../components/MinhMascot";

export interface Ep03CustomSceneProps {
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
 * 7 Bespoke Story-Choreographed Animated SVG Scenes for Episode 03
 * ("Tập 1/2: Nếu Robot và AI làm hết mọi việc — thì AI sẽ là người mua hàng?").
 * 21 word-synced micro-beats, zero jitter, 100% clean unbranded canvas.
 */
export const Ep03CustomScenes: React.FC<Ep03CustomSceneProps> = ({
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
  const dashFlow = -(frame * 1.8);

  const renderContent = () => {
    switch (sceneKey) {
      // =========================================================================
      // SCENE 1 (macro_zoom · NO MASCOT): AI 24/7 Factory Robot -> 100% Output vs 0% Wages -> Unsold Mountain
      // =========================================================================
      case "ep03_s1_robot_paradox": {
        const bOutput = getBeatFrame(subBeats, "zero_wage", 110);
        const bUnsold = getBeatFrame(subBeats, "unsold_mountain", 225);

        const enterT = beatProgress(frame, 0, 24);
        const outT = beatProgress(frame, bOutput, 28);
        const unsoldT = beatProgress(frame, bUnsold, 26);

        return (
          <g>
            {/* Left Sleek Wireframe Humanoid AI Robot */}
            <g transform={`translate(94, ${(74 + floatY * 0.6).toFixed(2)})`} opacity={enterT}>
              <line x1={108} y1={0} x2={108} y2={26} stroke="#06B6D4" strokeWidth={3} />
              <circle cx={108} cy={0} r={6} fill="#67E8F9" />
              <rect x={46} y={26} width={124} height={92} rx={22} fill="#081322" stroke="#06B6D4" strokeWidth={3} />
              <circle cx={86} cy={72} r={10} fill="#06B6D4" />
              <circle cx={130} cy={72} r={10} fill="#06B6D4" />
              <rect x={24} y={134} width={168} height={174} rx={24} fill="#081322" stroke={LINE_STROKE} strokeWidth={2.6} />
              <rect x={54} y={172} width={108} height={58} rx={12} fill="rgba(6,182,212,0.16)" stroke="#06B6D4" strokeWidth={2} />
              <text x={108} y={210} textAnchor="middle" fill="#67E8F9" fontSize={26} fontWeight={900} fontFamily={FONT_FAMILY}>
                AI 24/7
              </text>
              <text x={108} y={280} textAnchor="middle" fill="#94A3B8" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                LƯƠNG: $0
              </text>
            </g>

            {/* Right Gauges: Productivity 100% vs Consumer Demand 0% */}
            <g transform="translate(362, 92)" opacity={outT}>
              <rect x={0} y={0} width={398} height={134} rx={20} fill="#081422" stroke="#06B6D4" strokeWidth={2.6} />
              <text x={28} y={44} fill="#67E8F9" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                NĂNG SUẤT NHÀ MÁY: 100%
              </text>
              <rect x={28} y={66} width={342} height={26} rx={10} fill="rgba(148,163,184,0.14)" />
              <rect x={28} y={66} width={342 * outT} height={26} rx={10} fill="#06B6D4" />
              <text x={28} y={116} fill="#94A3B8" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                Không nghỉ phép · Không cần trả lương
              </text>

              <rect x={0} y={162} width={398} height={134} rx={20} fill="#140910" stroke="#FF4D5A" strokeWidth={2.6} />
              <text x={28} y={206} fill="#FDA4AF" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                SỨC MUA NGƯỜI DÂN: 0%
              </text>
              <rect x={28} y={228} width={342} height={26} rx={10} fill="rgba(148,163,184,0.14)" />
              <rect x={28} y={228} width={28} height={26} rx={10} fill="#FF4D5A" />
              <text x={28} y={278} fill="#94A3B8" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                Mất việc làm → Cạn kiệt thu nhập tiêu dùng
              </text>
            </g>

            {/* Beat 2: Unsold Mountain of Products Banner */}
            <g transform={`translate(68, ${(448 + (1 - unsoldT) * 32).toFixed(2)})`} opacity={unsoldT}>
              <rect x={0} y={0} width={684} height={222} rx={22} fill="#0A1220" stroke={LINE_STROKE} strokeWidth={2.2} />
              {/* Pyramid of Unsold Shipping Crates on Left */}
              {[
                { x: 48, y: 146 },
                { x: 112, y: 146 },
                { x: 176, y: 146 },
                { x: 80, y: 92 },
                { x: 144, y: 92 },
                { x: 112, y: 38 },
              ].map((bx, i) => (
                <rect
                  key={i}
                  x={bx.x}
                  y={bx.y}
                  width={54}
                  height={44}
                  rx={6}
                  fill="rgba(6,182,212,0.16)"
                  stroke="#06B6D4"
                  strokeWidth={2}
                />
              ))}
              <text x={454} y={88} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={28} fontWeight={900} fontFamily={FONT_FAMILY}>
                NÚI HÀNG HÓA KHỔNG LỒ
              </text>
              <text x={454} y={138} textAnchor="middle" fill="#FF4D5A" fontSize={36} fontWeight={900} fontFamily={FONT_FAMILY}>
                SẼ BÁN CHO AI?
              </text>
              <text x={454} y={178} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                Nghịch lý lớn nhất của kỷ nguyên tự động hóa
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 2 (data_cinema · NO MASCOT): Economic Money Circle -> Broken Wage Link -> 3 Dimmed Needs
      // =========================================================================
      case "ep03_s2_broken_circle": {
        const bCrack = getBeatFrame(subBeats, "crack_wage", 155);
        const bNeeds = getBeatFrame(subBeats, "no_spend", 260);

        const loopT = beatProgress(frame, 0, 26);
        const crackT = beatProgress(frame, bCrack, 24);
        const needsT = beatProgress(frame, bNeeds, 24);

        const orbitT = (frame % 90) / 90;
        const rad = orbitT * Math.PI * 2;
        const orbX = 410 + Math.cos(rad) * 195;
        const orbY = 248 + Math.sin(rad) * 130;

        const needs = [
          { label: "KHÔNG MUA CÀ PHÊ", x: 64 },
          { label: "KHÔNG THUÊ NHÀ", x: 304 },
          { label: "KHÔNG ĐI DU LỊCH", x: 544 },
        ];

        return (
          <g>
            {/* Closed Economic Flywheel Ellipse */}
            <ellipse
              cx={410}
              cy={248}
              rx={195}
              ry={130}
              fill="none"
              stroke={crackT > 0.3 ? "#FF4D5A" : "#10B981"}
              strokeWidth={3}
              strokeDasharray="12 8"
              strokeDashoffset={crackT > 0.5 ? 0 : dashFlow}
              opacity={loopT}
            />

            {/* Orbiting Green Money Particle (fades smoothly out when wage link cracks!) */}
            {1 - crackT > 0.02 ? (
              <g transform={`translate(${orbX.toFixed(2)}, ${orbY.toFixed(2)})`} opacity={loopT * (1 - crackT)}>
                <circle cx={0} cy={0} r={18} fill="rgba(16,185,129,0.32)" />
                <circle cx={0} cy={0} r={9} fill="#10B981" />
              </g>
            ) : null}

            {/* Top Node: DOANH NGHIỆP */}
            <g transform="translate(284, 72)" opacity={loopT}>
              <rect x={0} y={0} width={252} height={76} rx={16} fill="#0A1322" stroke={LINE_STROKE} strokeWidth={2.4} />
              <text x={126} y={46} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={24} fontWeight={900} fontFamily={FONT_FAMILY}>
                DOANH NGHIỆP
              </text>
            </g>

            {/* Right Node: TIỀN LƯƠNG (Cracked in Red on Beat 1!) */}
            <g transform="translate(524, 210)" opacity={loopT}>
              <rect
                x={0}
                y={0}
                width={236}
                height={80}
                rx={16}
                fill={crackT > 0.2 ? "#1C0910" : "#071E19"}
                stroke={crackT > 0.2 ? "#FF4D5A" : "#10B981"}
                strokeWidth={2.8}
              />
              <text x={118} y={36} textAnchor="middle" fill={crackT > 0.2 ? "#FF4D5A" : "#6EE7B7"} fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY}>
                {crackT > 0.35 ? "ĐỨT MẮT XÍCH LƯƠNG" : "TRẢ TIỀN LƯƠNG"}
              </text>
              <text x={118} y={64} textAnchor="middle" fill="#94A3B8" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                {crackT > 0.35 ? "Robot không nhận lương" : "Máu nuôi nền kinh tế"}
              </text>
            </g>

            {/* Left Node: NGƯỜI TIÊU DÙNG */}
            <g transform="translate(60, 210)" opacity={loopT}>
              <rect x={0} y={0} width={236} height={80} rx={16} fill="#0A1322" stroke={LINE_STROKE} strokeWidth={2.4} />
              <text x={118} y={36} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                NGƯỜI LAO ĐỘNG
              </text>
              <text x={118} y={64} textAnchor="middle" fill="#94A3B8" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                Chi tiêu quay về doanh thu
              </text>
            </g>

            {/* Bottom Center: DOANH THU */}
            <g transform="translate(274, 344)" opacity={loopT}>
              <rect x={0} y={0} width={272} height={70} rx={16} fill="#0A1322" stroke={crackT > 0.3 ? "#FF4D5A" : "#10B981"} strokeWidth={2.4} />
              <text x={136} y={44} textAnchor="middle" fill={crackT > 0.3 ? "#FDA4AF" : "#6EE7B7"} fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                {crackT > 0.35 ? "SỨC MUA SỤP ĐỔ ↘" : "DOANH THU QUAY VÒNG"}
              </text>
            </g>

            {/* Beat 2: 3 Crossed-Out Consumer Needs */}
            {needs.map((n, idx) => {
              const np = beatProgress(frame, bNeeds + idx * 8, 18);
              return (
                <g key={n.label} transform={`translate(${n.x}, ${(486 + (1 - np) * 24).toFixed(2)})`} opacity={np}>
                  <rect x={0} y={0} width={212} height={138} rx={18} fill="#140910" stroke="#FF4D5A" strokeWidth={2.2} />
                  <circle cx={106} cy={46} r={24} fill="rgba(255,77,90,0.16)" stroke="#FF4D5A" strokeWidth={2.4} />
                  <path d="M96 36 L116 56 M116 36 L96 56" stroke="#FF4D5A" strokeWidth={3.6} strokeLinecap="round" />
                  <text x={106} y={108} textAnchor="middle" fill="#FDA4AF" fontSize={18} fontWeight={900} fontFamily={FONT_FAMILY}>
                    {n.label}
                  </text>
                </g>
              );
            })}
          </g>
        );
      }

      // =========================================================================
      // SCENE 3 (split_reveal · NO MASCOT): Prisoner's Dilemma — Company A (AI -50%) vs Company B (Bankrupt)
      // =========================================================================
      case "ep03_s3_prisoner_dilemma": {
        const bCut = getBeatFrame(subBeats, "half_cost", 110);
        const bSqueeze = getBeatFrame(subBeats, "squeeze_demand", 250);

        const enterT = beatProgress(frame, 0, 22);
        const cutT = beatProgress(frame, bCut, 28);
        const sqT = beatProgress(frame, bSqueeze, 28);

        return (
          <g>
            {/* Left Card: Company A uses AI */}
            <g transform={`translate(${(54 - (1 - enterT) * 56).toFixed(2)}, 72)`} opacity={enterT}>
              <rect x={0} y={0} width={334} height={382} rx={22} fill="#071C19" stroke="#10B981" strokeWidth={2.8} />
              <text x={167} y={48} textAnchor="middle" fill="#6EE7B7" fontSize={24} fontWeight={900} fontFamily={FONT_FAMILY}>
                CÔNG TY A · DÙNG AI
              </text>
              <text x={167} y={84} textAnchor="middle" fill="#94A3B8" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                Cắt giảm nhân sự mạnh
              </text>
              {/* Cost bar dropping to 50% */}
              <rect x={38} y={122} width={258} height={34} rx={10} fill="rgba(148,163,184,0.14)" />
              <rect x={38} y={122} width={interpolate(cutT, [0, 1], [258, 124])} height={34} rx={10} fill="#10B981" />
              <text x={167} y={208} textAnchor="middle" fill="#10B981" fontSize={44} fontWeight={900} fontFamily={FONT_FAMILY}>
                -50% GIÁ
              </text>
              <rect x={44} y={248} width={246} height={86} rx={14} fill="rgba(16,185,129,0.14)" stroke="#10B981" strokeWidth={1.8} />
              <text x={167} y={286} textAnchor="middle" fill="#F8FAFC" fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY}>
                CHIẾM THỊ PHẦN
              </text>
              <text x={167} y={316} textAnchor="middle" fill="#6EE7B7" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                Sống sót ngắn hạn
              </text>
            </g>

            {/* Right Card: Company B keeps human workforce */}
            <g transform={`translate(${(432 + (1 - enterT) * 56).toFixed(2)}, 72)`} opacity={enterT}>
              <rect x={0} y={0} width={334} height={382} rx={22} fill="#140910" stroke="#FF4D5A" strokeWidth={2.6} />
              <text x={167} y={48} textAnchor="middle" fill="#FDA4AF" fontSize={24} fontWeight={900} fontFamily={FONT_FAMILY}>
                CÔNG TY B · GIỮ NGƯỜI
              </text>
              <text x={167} y={84} textAnchor="middle" fill="#94A3B8" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                Giữ nguyên bộ máy cũ
              </text>
              {/* Full 100% Red Cost Bar */}
              <rect x={38} y={122} width={258} height={34} rx={10} fill="#FF4D5A" />
              <text x={167} y={208} textAnchor="middle" fill="#FF4D5A" fontSize={42} fontWeight={900} fontFamily={FONT_FAMILY}>
                100% PHÍ
              </text>
              <rect x={44} y={248} width={246} height={86} rx={14} fill="rgba(255,77,90,0.16)" stroke="#FF4D5A" strokeWidth={1.8} opacity={cutT} />
              <text x={167} y={286} textAnchor="middle" fill="#FF4D5A" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY} opacity={cutT}>
                PHÁ SẢN TRƯỚC!
              </text>
              <text x={167} y={316} textAnchor="middle" fill="#FDA4AF" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY} opacity={cutT}>
                Không cạnh tranh nổi giá
              </text>
            </g>

            {/* Beat 2: Collective Demand Squeeze Panel Below */}
            <g transform={`translate(54, ${(502 + (1 - sqT) * 28).toFixed(2)})`} opacity={sqT}>
              <rect x={0} y={0} width={712} height={172} rx={22} fill="#141108" stroke={pal.main} strokeWidth={2.6} />
              <text x={356} y={46} textAnchor="middle" fill={pal.soft} fontSize={23} fontWeight={900} fontFamily={FONT_FAMILY}>
                NGHỊCH LÝ TÙ NHÂN KINH TẾ
              </text>
              {/* Compressing Demand Bar */}
              <rect x={54} y={74} width={604} height={34} rx={12} fill="rgba(148,163,184,0.14)" />
              <rect
                x={54 + interpolate(sqT, [0, 1], [0, 200])}
                y={74}
                width={interpolate(sqT, [0, 1], [604, 204])}
                height={34}
                rx={12}
                fill="#FF4D5A"
              />
              <text x={356} y={146} textAnchor="middle" fill="#CBD5E1" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                Từng công ty tối ưu riêng → Vô tình bóp nghẹt sức mua chung
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 4 (mascot_in_world): Minh beside Scenario 1 Board -> Robot Tax Valve -> UBI Citizen Stream
      // =========================================================================
      case "ep03_s4_robot_tax_ubi": {
        const bTax = getBeatFrame(subBeats, "tax_valve", 105);
        const bUbi = getBeatFrame(subBeats, "ubi_stream", 230);

        const boardT = beatProgress(frame, 0, 22);
        const taxT = beatProgress(frame, bTax, 26);
        const ubiT = beatProgress(frame, bUbi, 28);

        return (
          <g>
            {/* Minh standing inside macro board pointing smoothly */}
            <g transform="translate(8, 178)" opacity={boardT}>
              <MinhMascot pose="hold_card" accentColor="emerald" scale={0.96} voiceLevel={voiceLevel} />
            </g>

            {/* Right Holographic Policy Board */}
            <g transform="translate(224, 54)" opacity={boardT}>
              <rect x={0} y={0} width={548} height={616} rx={24} fill="rgba(8, 22, 22, 0.88)" stroke="#10B981" strokeWidth={2.4} />
              <text x={274} y={46} textAnchor="middle" fill="#6EE7B7" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                KỊCH BẢN 1 · VÒNG TÁI PHÂN PHỐI UBI
              </text>

              {/* Top Source: AI & Robot Mega-Corps */}
              <rect x={54} y={72} width={440} height={82} rx={16} fill="#0A1322" stroke="#06B6D4" strokeWidth={2.2} />
              <text x={274} y={108} textAnchor="middle" fill="#67E8F9" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                TẬP ĐOÀN AI &amp; NHÀ MÁY ROBOT
              </text>
              <text x={274} y={136} textAnchor="middle" fill="#94A3B8" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                Lợi nhuận siêu ngạch từ tự động hóa
              </text>

              {/* Downward Tax Pipeline */}
              <line x1={274} y1={154} x2={274} y2={244} stroke="#10B981" strokeWidth={4} strokeDasharray="10 8" strokeDashoffset={dashFlow} opacity={taxT} />

              {/* Beat 1: Robot Tax Valve */}
              <g transform={`translate(54, ${(244 + (1 - taxT) * 18).toFixed(2)})`} opacity={taxT}>
                <rect x={0} y={0} width={440} height={92} rx={18} fill="#08241E" stroke="#10B981" strokeWidth={2.8} />
                <text x={220} y={40} textAnchor="middle" fill="#10B981" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                  THUẾ ROBOT &amp; NĂNG SUẤT AI
                </text>
                <text x={220} y={70} textAnchor="middle" fill="#CBD5E1" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                  Nhà nước thu trên năng suất máy móc
                </text>
              </g>

              {/* Fan-out distribution lines */}
              <g opacity={ubiT}>
                {[92, 214, 336, 456].map((tx) => (
                  <line
                    key={tx}
                    x1={274}
                    y1={336}
                    x2={tx}
                    y2={428}
                    stroke="#10B981"
                    strokeWidth={2.4}
                    strokeDasharray="8 8"
                    strokeDashoffset={dashFlow}
                  />
                ))}
              </g>

              {/* Beat 2: 4 Citizen UBI Cards */}
              {[36, 158, 280, 402].map((cx, idx) => {
                const cp = beatProgress(frame, bUbi + idx * 6, 16);
                return (
                  <g key={cx} transform={`translate(${cx}, ${(428 + (1 - cp) * 20).toFixed(2)})`} opacity={cp}>
                    <rect x={0} y={0} width={110} height={102} rx={14} fill="#0A1A1A" stroke="#6EE7B7" strokeWidth={2} />
                    <text x={55} y={44} textAnchor="middle" fill="#10B981" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                      UBI
                    </text>
                    <text x={55} y={78} textAnchor="middle" fill="#CBD5E1" fontSize={15} fontWeight={700} fontFamily={FONT_FAMILY}>
                      Dân #{idx + 1}
                    </text>
                  </g>
                );
              })}

              <text x={274} y={578} textAnchor="middle" fill="#6EE7B7" fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY} opacity={ubiT}>
                GIỮ VÒNG TRÒN TIÊU DÙNG KHÔNG SỤP ĐỔ
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 5 (data_cinema · NO MASCOT): Stratified Wealth Pyramid + Cheap Goods vs Soaring Scarce Assets
      // =========================================================================
      case "ep03_s5_wealth_pyramid": {
        const bCheap = getBeatFrame(subBeats, "cheap_goods", 160);
        const bScarce = getBeatFrame(subBeats, "scarce_assets", 250);

        const pyrT = beatProgress(frame, 0, 28);
        const cheapT = beatProgress(frame, bCheap, 24);
        const scarceT = beatProgress(frame, bScarce, 28);

        return (
          <g>
            {/* Central 3-Tier Asset Pyramid */}
            <g opacity={pyrT} transform={`translate(0, ${((1 - pyrT) * 28).toFixed(2)})`}>
              {/* Base Tier */}
              <polygon points="64,418 756,418 672,316 148,316" fill="#0C111E" stroke={LINE_MUTED} strokeWidth={2} />
              <text x={410} y={376} textAnchor="middle" fill="#94A3B8" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
                LAO ĐỘNG PHỔ THÔNG &amp; HÀNG ĐẠI TRÀ
              </text>

              {/* Middle Tier */}
              <polygon points="158,304 662,304 578,202 242,202" fill="#131126" stroke="#A855F7" strokeWidth={2.2} />
              <text x={410} y={264} textAnchor="middle" fill="#D8B4FE" fontSize={19.5} fontWeight={900} fontFamily={FONT_FAMILY}>
                ĐẤT ĐẸP · NĂNG LƯỢNG · VỐN
              </text>

              {/* Glowing Apex Tier */}
              <polygon points="252,190 568,190 410,48" fill="rgba(168,85,247,0.22)" stroke="#A855F7" strokeWidth={3.2} />
              <text x={410} y={142} textAnchor="middle" fill="#F8FAFC" fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY}>
                CỔ PHẦN AI
              </text>
              <text x={410} y={172} textAnchor="middle" fill="#D8B4FE" fontSize={16.5} fontWeight={900} fontFamily={FONT_FAMILY}>
                DATA CENTER · ĐIỆN
              </text>
            </g>

            {/* Bottom Diverging Price Cards: Cheap Mass Goods vs Soaring Scarce Assets */}
            <g transform={`translate(56, ${(468 + (1 - cheapT) * 24).toFixed(2)})`} opacity={cheapT}>
              <rect x={0} y={0} width={334} height={206} rx={20} fill="#0A1320" stroke="#06B6D4" strokeWidth={2.4} />
              <text x={167} y={48} textAnchor="middle" fill="#67E8F9" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                HÀNG HÓA PHỔ THÔNG
              </text>
              <text x={167} y={114} textAnchor="middle" fill="#06B6D4" fontSize={44} fontWeight={900} fontFamily={FONT_FAMILY}>
                SIÊU RẺ ↘
              </text>
              <text x={167} y={164} textAnchor="middle" fill="#94A3B8" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                Robot sản xuất chi phí gần bằng 0
              </text>
            </g>

            <g transform={`translate(430, ${(468 + (1 - scarceT) * 24).toFixed(2)})`} opacity={scarceT}>
              <rect x={0} y={0} width={334} height={206} rx={20} fill="#180F26" stroke="#F59E0B" strokeWidth={2.8} />
              <text x={167} y={48} textAnchor="middle" fill="#FCD34D" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                TÀI SẢN KHAN HIẾM
              </text>
              <text x={167} y={114} textAnchor="middle" fill="#F59E0B" fontSize={42} fontWeight={900} fontFamily={FONT_FAMILY}>
                TĂNG MẠNH ↗
              </text>
              <text x={167} y={164} textAnchor="middle" fill="#CBD5E1" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
                Đất đẹp · Điện · Cổ phần đầu ngành
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 6 (mascot_in_world): Minh behind Control Desk -> Labor Value Falls to Electricity Cost vs Asset Ownership Rises
      // =========================================================================
      case "ep03_s6_own_the_machine": {
        const bAsset = getBeatFrame(subBeats, "own_assets", 145);
        const bCtrl = getBeatFrame(subBeats, "control_ai", 265);

        const wallT = beatProgress(frame, 0, 26);
        const assetT = beatProgress(frame, bAsset, 36);
        const ctrlT = beatProgress(frame, bCtrl, 24);
        const dropDash = interpolate(wallT, [0, 1], [340, 0]);
        const riseDash = interpolate(assetT, [0, 1], [380, 0]);

        return (
          <g>
            {/* Giant Split Wall Monitor behind Minh's Control Desk */}
            <rect x={54} y={50} width={712} height={338} rx={24} fill="#091120" stroke={LINE_STROKE} strokeWidth={2.4} />

            {/* Left Half: Declining Repetitive Labor Curve */}
            <text x={92} y={96} fill="#FDA4AF" fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY}>
              LAO ĐỘNG LẶP LẠI
            </text>
            <line x1={92} y1={320} x2={376} y2={320} stroke="#FF4D5A" strokeWidth={2} strokeDasharray="8 8" />
            <text x={92} y={352} fill="#94A3B8" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
              SÀN: CHI PHÍ TIỀN ĐIỆN
            </text>
            <path
              d="M96 142 C176 154, 246 266, 364 312"
              fill="none"
              stroke="#FF4D5A"
              strokeWidth={5.5}
              strokeLinecap="round"
              strokeDasharray={340}
              strokeDashoffset={dropDash}
            />

            {/* Divider */}
            <line x1={410} y1={82} x2={410} y2={358} stroke={LINE_MUTED} strokeWidth={1.6} />

            {/* Right Half: Rising Cash-Flow Assets & AI Leverage */}
            <text x={446} y={96} fill="#FCD34D" fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY}>
              SỞ HỮU TÀI SẢN &amp; AI
            </text>
            <path
              d="M452 316 C530 296, 616 210, 728 122"
              fill="none"
              stroke="#F59E0B"
              strokeWidth={6}
              strokeLinecap="round"
              strokeDasharray={380}
              strokeDashoffset={riseDash}
            />
            <text x={726} y={168} textAnchor="end" fill="#6EE7B7" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY} opacity={assetT}>
              DÒNG TIỀN ↗
            </text>

            {/* Minh Seated Behind Executive Control Desk (waist-up!) */}
            <g transform="translate(76, 366)">
              <MinhMascot pose="explain" accentColor="amber" scale={0.96} voiceLevel={voiceLevel} cropDesk={true} />
            </g>

            {/* Foreground Control Console */}
            <rect x={48} y={554} width={724} height={154} rx={18} fill="#0D1628" stroke={pal.border} strokeWidth={2.4} />
            <g transform={`translate(284, ${(574 + (1 - ctrlT) * 20).toFixed(2)})`} opacity={0.4 + 0.6 * ctrlT}>
              <rect x={0} y={0} width={458} height={114} rx={16} fill="#16130A" stroke="#F59E0B" strokeWidth={2.6} />
              <text x={229} y={42} textAnchor="middle" fill="#FCD34D" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                CÔNG THỨC SINH TỒN 10 NĂM TỚI
              </text>
              <text x={229} y={84} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={19} fontWeight={900} fontFamily={FONT_FAMILY}>
                SỞ HỮU TÀI SẢN · ĐIỀU KHIỂN CÔNG CỤ AI
              </text>
            </g>
          </g>
        );
      }

      // =========================================================================
      // SCENE 7 (mascot_in_world): Future Scenario Debate Poll (1 vs 2) + Minh Inviting Save & Part 2
      // =========================================================================
      case "ep03_s7_future_poll": {
        const bSide2 = getBeatFrame(subBeats, "show_side_2", 95);
        const bSave = getBeatFrame(subBeats, "invite_save", 190);

        const s1T = beatProgress(frame, 0, 24);
        const s2T = beatProgress(frame, bSide2, 24);
        const saveT = beatProgress(frame, bSave, 24);
        const glow1 = saveT * (0.5 + 0.5 * Math.sin(frame * 0.085));
        const glow2 = saveT * (0.5 - 0.5 * Math.sin(frame * 0.085));

        return (
          <g>
            {/* Card 1: Robot Tax & UBI */}
            <g transform={`translate(${(54 - (1 - s1T) * 70).toFixed(2)}, 76)`} opacity={s1T}>
              <rect x={0} y={0} width={338} height={244} rx={22} fill="#0A1322" stroke={LINE_STROKE} strokeWidth={2} />
              <rect x={0} y={0} width={338} height={244} rx={22} fill="rgba(16,185,129,0.16)" stroke="#10B981" strokeWidth={3} opacity={glow1} />
              <circle cx={169} cy={62} r={30} fill="rgba(16,185,129,0.18)" stroke="#10B981" strokeWidth={2.5} />
              <text x={169} y={73} textAnchor="middle" fill="#6EE7B7" fontSize={32} fontWeight={900} fontFamily={FONT_FAMILY}>
                1
              </text>
              <text x={169} y={142} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={24} fontWeight={900} fontFamily={FONT_FAMILY}>
                THUẾ ROBOT &amp; UBI
              </text>
              <text x={169} y={182} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                Tái phân phối thu nhập
              </text>
              <text x={169} y={208} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                cơ bản cho toàn dân
              </text>
            </g>

            {/* Card 2: Stratified Wealth Gap */}
            <g transform={`translate(${(428 + (1 - s2T) * 70).toFixed(2)}, 76)`} opacity={s2T}>
              <rect x={0} y={0} width={338} height={244} rx={22} fill="#0A1322" stroke={LINE_STROKE} strokeWidth={2} />
              <rect x={0} y={0} width={338} height={244} rx={22} fill="rgba(168,85,247,0.18)" stroke="#A855F7" strokeWidth={3} opacity={glow2} />
              <circle cx={169} cy={62} r={30} fill="rgba(168,85,247,0.18)" stroke="#A855F7" strokeWidth={2.5} />
              <text x={169} y={73} textAnchor="middle" fill="#D8B4FE" fontSize={32} fontWeight={900} fontFamily={FONT_FAMILY}>
                2
              </text>
              <text x={169} y={142} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={24} fontWeight={900} fontFamily={FONT_FAMILY}>
                PHÂN HÓA GIÀU NGHÈO
              </text>
              <text x={169} y={182} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                Tiền chảy về nhóm sở hữu
              </text>
              <text x={169} y={208} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                cổ phần &amp; hạ tầng AI
              </text>
            </g>

            {/* Minh below inviting save & vote */}
            <g transform={`translate(82, ${(392 + (1 - s1T) * 26).toFixed(2)})`} opacity={s1T}>
              <MinhMascot pose="cta_invite" accentColor="cyan" scale={0.98} voiceLevel={voiceLevel} />
            </g>

            <g transform={`translate(306, ${(436 + (1 - saveT) * 24).toFixed(2)})`} opacity={0.35 + 0.65 * saveT}>
              <rect x={0} y={0} width={452} height={154} rx={22} fill="#081822" stroke="#06B6D4" strokeWidth={2.8} />
              <text x={226} y={54} textAnchor="middle" fill="#67E8F9" fontSize={22} fontWeight={900} fontFamily={FONT_FAMILY}>
                LƯU VIDEO · BÌNH LUẬN 1 HOẶC 2
              </text>
              <text x={226} y={96} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={20} fontWeight={700} fontFamily={FONT_FAMILY}>
                Bấm Follow kênh để xem tiếp
              </text>
              <text x={226} y={128} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={400} fontFamily={FONT_FAMILY}>
                Tập 2/2: 3 loại tài sản sống sót kỷ nguyên AI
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
