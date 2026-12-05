import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ACCENT_PALETTES, FONT_FAMILY, LINE_MUTED, LINE_STROKE, TEXT_PRIMARY } from "../theme";
import { AccentColor, VisualType } from "../types";

interface SceneVisualsProps {
  visualType: VisualType;
  accentColor: AccentColor;
  calloutValue?: string;
  calloutSub?: string;
  width?: number;
  height?: number;
  staticComplete?: boolean;
}

export const SceneVisuals: React.FC<SceneVisualsProps> = ({
  visualType,
  accentColor,
  calloutValue = "",
  calloutSub = "",
  width = 640,
  height = 500,
  staticComplete = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pal = ACCENT_PALETTES[accentColor];

  const pop = staticComplete
    ? 1
    : spring({
        frame,
        fps,
        config: { damping: 16, stiffness: 120, mass: 0.8 },
      });
  const pulse = staticComplete ? 1 : 0.78 + 0.22 * Math.sin(frame * 0.11);
  const floatY = staticComplete ? 0 : Math.sin(frame * 0.065) * 5;
  const dashFlow = staticComplete ? 0 : -(frame * 2.2) % 36;

  const renderGraphic = () => {
    switch (visualType) {
      case "salary_vs_wealth": {
        const barH = interpolate(pop, [0, 1], [0, 210]);
        return (
          <g>
            {/* Left spotlight cone over glowing $1 coin */}
            <polygon points="95,30 165,30 215,355 45,355" fill={pal.bgTint} opacity={0.55 * pulse} />
            <circle
              cx={130}
              cy={245 + floatY * 0.7}
              r={58}
              fill="rgba(245,158,11,0.14)"
              stroke={pal.main}
              strokeWidth={3}
            />
            <circle cx={130} cy={245 + floatY * 0.7} r={46} fill="none" stroke={pal.soft} strokeWidth={1.2} strokeDasharray="5 5" />
            <text
              x={130}
              y={260 + floatY * 0.7}
              textAnchor="middle"
              fill={pal.main}
              fontSize={44}
              fontWeight={900}
              fontFamily={FONT_FAMILY}
            >
              $1
            </text>
            <text x={130} y={336} textAnchor="middle" fill="#94A3B8" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
              TIỀN LƯƠNG / NĂM
            </text>

            {/* Connecting glowing flow line */}
            <path
              d="M198 245 C255 245, 255 180, 315 180"
              fill="none"
              stroke={pal.main}
              strokeWidth={2.4}
              strokeDasharray="8 8"
              strokeDashoffset={dashFlow}
            />

            {/* Right: Minimalist skyscraper + private jet + yacht */}
            <g transform={`translate(320, ${360 - barH})`}>
              <rect x={20} y={0} width={110} height={barH} rx={6} fill="#0B1222" stroke={LINE_STROKE} strokeWidth={2.2} />
              {[0, 1, 2, 3, 4].map((r) =>
                r * 34 + 18 < barH ? (
                  <g key={r}>
                    <rect x={36} y={18 + r * 34} width={22} height={14} rx={2} fill={r === 1 ? pal.main : "rgba(148,163,184,0.22)"} />
                    <rect x={68} y={18 + r * 34} width={22} height={14} rx={2} fill={r === 0 ? pal.main : "rgba(148,163,184,0.22)"} />
                    <rect x={100} y={18 + r * 34} width={16} height={14} rx={2} fill="rgba(148,163,184,0.18)" />
                  </g>
                ) : null
              )}
            </g>

            {/* Right secondary luxury tower */}
            <rect
              x={468}
              y={210}
              width={92}
              height={150}
              rx={6}
              fill="#0B1222"
              stroke={LINE_MUTED}
              strokeWidth={2}
            />
            {/* Minimalist private jet silhouette above */}
            <g transform={`translate(425, ${82 + floatY})`}>
              <path
                d="M10 30 L78 24 L112 10 L122 14 L96 28 L138 28 L148 20 L154 22 L144 35 L96 36 L114 50 L102 52 L74 36 L16 36 Z"
                fill={pal.bgTint}
                stroke={pal.main}
                strokeWidth={2.2}
                strokeLinejoin="round"
              />
            </g>
            <text x={450} y={388} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
              BIỆT THỰ · CHUYÊN CƠ · CỔ PHIẾU
            </text>
          </g>
        );
      }

      case "tax_shield": {
        const sliceShift = interpolate(pop, [0, 1], [0, 22]);
        return (
          <g>
            {/* Tax document card on left */}
            <rect x={62} y={70} width={220} height={270} rx={14} fill="#0B1222" stroke={LINE_STROKE} strokeWidth={2.2} />
            <text x={92} y={115} fill={TEXT_PRIMARY} fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
              HỒ SƠ THUẾ
            </text>
            <line x1={92} y1={134} x2={250} y2={134} stroke={LINE_MUTED} strokeWidth={1.6} />
            {[0, 1, 2].map((i) => (
              <g key={i} transform={`translate(92, ${156 + i * 44})`}>
                <rect x={0} y={0} width={156} height={24} rx={5} fill="rgba(148,163,184,0.1)" />
                <rect x={0} y={0} width={i === 2 ? 98 : 132} height={24} rx={5} fill={i === 2 ? pal.bgTint : "rgba(148,163,184,0.16)"} />
              </g>
            ))}
            {/* Red stamp box */}
            <g transform="translate(110, 286) rotate(-7)">
              <rect x={0} y={0} width={144} height={40} rx={6} fill="rgba(255,77,90,0.16)" stroke={pal.main} strokeWidth={2.5} />
              <text x={72} y={27} textAnchor="middle" fill={pal.main} fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                -37% CẮT NGAY
              </text>
            </g>

            {/* Right: Donut gauge showing chunk sliced out */}
            <g transform="translate(445, 205)">
              <circle cx={0} cy={0} r={108} fill="none" stroke="rgba(148,163,184,0.22)" strokeWidth={26} />
              <circle
                cx={0}
                cy={0}
                r={108}
                fill="none"
                stroke={pal.main}
                strokeWidth={26}
                strokeDasharray="252 680"
                transform={`translate(${sliceShift * 0.45}, ${-sliceShift * 0.45}) rotate(-90)`}
              />
              <text x={0} y={8} textAnchor="middle" fill={pal.main} fontSize={44} fontWeight={900} fontFamily={FONT_FAMILY}>
                -37%
              </text>
              <text x={0} y={38} textAnchor="middle" fill="#94A3B8" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
                THUẾ THU NHẬP
              </text>
            </g>
          </g>
        );
      }

      case "borrow_loop": {
        const angle = (frame * 2.1) % 360;
        const rad = (angle * Math.PI) / 180;
        const orbX = 310 + Math.cos(rad) * 142;
        const orbY = 205 + Math.sin(rad) * 118;
        const nodes = [
          { x: 310, y: 78, num: "01", label: "MUA TÀI SẢN", sub: "Cổ phiếu tăng giá" },
          { x: 472, y: 278, num: "02", label: "THẾ CHẤP VAY", sub: "Nhận tiền mặt 0% thuế" },
          { x: 148, y: 278, num: "03", label: "GIỮ TRỌN ĐỜI", sub: "Không bán · Không lỗ thuế" },
        ];
        return (
          <g>
            {/* Glowing orbital ring */}
            <ellipse
              cx={310}
              cy={205}
              rx={142}
              ry={118}
              fill="none"
              stroke={pal.border}
              strokeWidth={2.2}
              strokeDasharray="10 8"
              strokeDashoffset={dashFlow}
            />
            {/* Moving luminous particle along the money loop */}
            <circle cx={orbX} cy={orbY} r={10} fill={pal.main} opacity={0.95} />
            <circle cx={orbX} cy={orbY} r={22} fill={pal.glow} opacity={0.6 * pulse} />

            {nodes.map((n, i) => (
              <g key={i} transform={`translate(${n.x - 102}, ${n.y - 42})`}>
                <rect
                  x={0}
                  y={0}
                  width={204}
                  height={84}
                  rx={14}
                  fill="#0A1120"
                  stroke={i === Math.floor((frame / 45) % 3) ? pal.main : LINE_STROKE}
                  strokeWidth={i === Math.floor((frame / 45) % 3) ? 2.8 : 1.8}
                />
                <text x={18} y={32} fill={pal.main} fontSize={18} fontWeight={900} fontFamily={FONT_FAMILY}>
                  {n.num} · {n.label}
                </text>
                <text x={18} y={60} fill="#94A3B8" fontSize={16} fontWeight={400} fontFamily={FONT_FAMILY}>
                  {n.sub}
                </text>
              </g>
            ))}
          </g>
        );
      }

      case "vs_balance": {
        const parts = calloutValue.includes("|") ? calloutValue.split("|").map((s) => s.trim()) : ["THU NHẬP: -37%", "TIỀN VAY: 0%"];
        const leftText = parts[0] || "CÁCH CŨ";
        const rightText = parts[1] || "CÁCH MỚI";
        return (
          <g>
            {/* Left card (Red penalty) */}
            <g transform={`translate(34, ${88 + (1 - pop) * 30})`}>
              <rect x={0} y={0} width={258} height={252} rx={18} fill="#0D101B" stroke="rgba(255,77,90,0.65)" strokeWidth={2.4} />
              <circle cx={129} cy={72} r={34} fill="rgba(255,77,90,0.15)" stroke="#FF4D5A" strokeWidth={2.5} />
              <path d="M115 58 L143 86 M143 58 L115 86" stroke="#FF4D5A" strokeWidth={4} strokeLinecap="round" />
              <text x={129} y={148} textAnchor="middle" fill="#FDA4AF" fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                {leftText.slice(0, 22)}
              </text>
              <text x={129} y={192} textAnchor="middle" fill="#94A3B8" fontSize={17} fontWeight={400} fontFamily={FONT_FAMILY}>
                Bị cắt trực tiếp &amp;
              </text>
              <text x={129} y={218} textAnchor="middle" fill="#94A3B8" fontSize={17} fontWeight={400} fontFamily={FONT_FAMILY}>
                mất quyền sở hữu
              </text>
            </g>

            {/* VS pill center */}
            <circle cx={310} cy={214} r={28} fill="#060911" stroke={pal.main} strokeWidth={2.5} />
            <text x={310} y={222} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY}>
              VS
            </text>

            {/* Right card (Accent / Emerald winner) */}
            <g transform={`translate(328, ${88 + (1 - pop) * 30})`}>
              <rect x={0} y={0} width={258} height={252} rx={18} fill="#09161D" stroke={pal.main} strokeWidth={2.8} />
              <circle cx={129} cy={72} r={34} fill={pal.bgTint} stroke={pal.main} strokeWidth={2.5} />
              <path d="M113 72 L124 84 L147 59" fill="none" stroke={pal.main} strokeWidth={4.2} strokeLinecap="round" strokeLinejoin="round" />
              <text x={129} y={148} textAnchor="middle" fill={pal.soft} fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
                {rightText.slice(0, 22)}
              </text>
              <text x={129} y={192} textAnchor="middle" fill="#CBD5E1" fontSize={17} fontWeight={400} fontFamily={FONT_FAMILY}>
                Giữ nguyên tài sản &amp;
              </text>
              <text x={129} y={218} textAnchor="middle" fill="#CBD5E1" fontSize={17} fontWeight={400} fontFamily={FONT_FAMILY}>
                tối ưu dòng tiền
              </text>
            </g>
          </g>
        );
      }

      case "asset_pyramid": {
        const bars = [64, 102, 148, 200, 262];
        const debtY = 268;
        return (
          <g>
            {/* Axis lines */}
            <line x1={64} y1={352} x2={560} y2={352} stroke={LINE_STROKE} strokeWidth={2} />
            <line x1={64} y1={72} x2={64} y2={352} stroke={LINE_MUTED} strokeWidth={1.6} />

            {/* Ascending glowing wealth bars */}
            {bars.map((h, i) => {
              const curH = staticComplete
                ? h
                : h * spring({ frame: Math.max(0, frame - i * 4), fps, config: { damping: 14, stiffness: 120 } });
              const x = 104 + i * 86;
              const isTop = i === bars.length - 1;
              return (
                <g key={i}>
                  <rect
                    x={x}
                    y={352 - curH}
                    width={54}
                    height={curH}
                    rx={8}
                    fill={isTop ? pal.main : pal.bgTint}
                    stroke={pal.main}
                    strokeWidth={2.2}
                  />
                  <text
                    x={x + 27}
                    y={378}
                    textAnchor="middle"
                    fill="#94A3B8"
                    fontSize={16}
                    fontWeight={700}
                    fontFamily={FONT_FAMILY}
                  >
                    N{i + 1}
                  </text>
                </g>
              );
            })}

            {/* Flat low-interest debt line */}
            <line
              x1={78}
              y1={debtY}
              x2={548}
              y2={debtY - 12}
              stroke="#FF4D5A"
              strokeWidth={2.6}
              strokeDasharray="9 7"
            />
            <rect x={82} y={232} width={166} height={30} rx={6} fill="rgba(255,77,90,0.18)" stroke="#FF4D5A" strokeWidth={1.5} />
            <text x={165} y={252} textAnchor="middle" fill="#FDA4AF" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
              LÃI VAY ~4%/NĂM
            </text>

            {/* Spread arrow */}
            <text x={440} y={84} textAnchor="middle" fill={pal.soft} fontSize={24} fontWeight={900} fontFamily={FONT_FAMILY}>
              TÀI SẢN +12%/NĂM ↗
            </text>
          </g>
        );
      }

      case "vault_lock": {
        const ringR = 106 + Math.sin(frame * 0.14) * 6;
        return (
          <g transform="translate(310, 206)">
            <circle cx={0} cy={0} r={ringR + 22} fill="none" stroke={pal.glow} strokeWidth={2} opacity={0.6 * pulse} />
            <circle cx={0} cy={0} r={ringR} fill="#0A1120" stroke={pal.main} strokeWidth={3} />
            <circle cx={0} cy={0} r={74} fill="none" stroke={LINE_STROKE} strokeWidth={2} strokeDasharray="12 8" />
            {/* Lock body */}
            <path
              d="M-28 -10 L-28 -36 C-28 -54, 28 -54, 28 -36 L28 -10"
              fill="none"
              stroke={TEXT_PRIMARY}
              strokeWidth={6}
              strokeLinecap="round"
            />
            <rect x={-42} y={-12} width={84} height={66} rx={12} fill="#111A2E" stroke={pal.main} strokeWidth={3} />
            <circle cx={0} cy={16} r={9} fill={pal.main} />
            <line x1={0} y1={24} x2={0} y2={40} stroke={pal.main} strokeWidth={4.5} strokeLinecap="round" />
          </g>
        );
      }

      case "bank_phone": {
        return (
          <g transform={`translate(172, ${46 + floatY * 0.6})`}>
            {/* Smartphone silhouette */}
            <rect x={0} y={0} width={276} height={352} rx={34} fill="#09101E" stroke={LINE_STROKE} strokeWidth={2.6} />
            <rect x={100} y={14} width={76} height={10} rx={5} fill="#1E293B" />
            <text x={138} y={64} textAnchor="middle" fill="#94A3B8" fontSize={17} fontWeight={700} fontFamily={FONT_FAMILY}>
              07:00 · NGÂN HÀNG
            </text>

            {/* Glowing transfer alert card */}
            <rect
              x={18}
              y={88}
              width={240}
              height={138}
              rx={16}
              fill={pal.bgTint}
              stroke={pal.main}
              strokeWidth={2.8}
            />
            <text x={138} y={124} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
              BIẾN ĐỘNG SỐ DƯ
            </text>
            <text x={138} y={168} textAnchor="middle" fill={pal.main} fontSize={32} fontWeight={900} fontFamily={FONT_FAMILY}>
              +50 TỶ ĐỒNG
            </text>
            <text x={138} y={202} textAnchor="middle" fill="#CBD5E1" fontSize={15} fontWeight={400} fontFamily={FONT_FAMILY}>
              Số dư khả dụng: 50.008.210.000đ
            </text>

            {/* Bottom action buttons */}
            <rect x={24} y={252} width={104} height={44} rx={10} fill="#111C31" stroke={LINE_MUTED} strokeWidth={1.6} />
            <text x={76} y={280} textAnchor="middle" fill="#CBD5E1" fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
              CHUYỂN TIỀN
            </text>
            <rect x={148} y={252} width={104} height={44} rx={10} fill={pal.bgTint} stroke={pal.main} strokeWidth={1.8} />
            <text x={200} y={280} textAnchor="middle" fill={pal.soft} fontSize={16} fontWeight={700} fontFamily={FONT_FAMILY}>
              KHÓA THẺ
            </text>
          </g>
        );
      }

      case "cash_stack": {
        const tallH = interpolate(pop, [0, 1], [10, 260]);
        return (
          <g>
            <line x1={74} y1={356} x2={546} y2={356} stroke={LINE_STROKE} strokeWidth={2} />
            {/* Left tiny salary bar */}
            <rect x={120} y={322} width={96} height={34} rx={6} fill="rgba(148,163,184,0.22)" stroke={LINE_STROKE} strokeWidth={2} />
            <text x={168} y={306} textAnchor="middle" fill="#94A3B8" fontSize={19} fontWeight={700} fontFamily={FONT_FAMILY}>
              15 TRIỆU / THÁNG
            </text>

            {/* Right towering stack of banknotes */}
            <g>
              <rect x={352} y={356 - tallH} width={142} height={tallH} rx={10} fill={pal.bgTint} stroke={pal.main} strokeWidth={2.8} />
              {[0, 1, 2, 3, 4, 5, 6].map((i) =>
                i * 34 + 24 < tallH ? (
                  <line
                    key={i}
                    x1={368}
                    y1={356 - tallH + 24 + i * 34}
                    x2={478}
                    y2={356 - tallH + 24 + i * 34}
                    stroke={pal.soft}
                    strokeWidth={1.8}
                    opacity={0.65}
                  />
                ) : null
              )}
              <text x={423} y={356 - tallH - 18} textAnchor="middle" fill={pal.main} fontSize={32} fontWeight={900} fontFamily={FONT_FAMILY}>
                50 TỶ ĐỒNG
              </text>
            </g>
          </g>
        );
      }

      case "checklist_audit": {
        const scanY = 128 + ((frame * 2.4) % 190);
        return (
          <g>
            <rect x={118} y={56} width={346} height={310} rx={18} fill="#0A1120" stroke={LINE_STROKE} strokeWidth={2.2} />
            <text x={150} y={102} fill={TEXT_PRIMARY} fontSize={21} fontWeight={900} fontFamily={FONT_FAMILY}>
              NHẬT KÝ TRUY VẾT GIAO DỊCH
            </text>
            {["01 · Mã giao dịch liên ngân hàng", "02 · Định danh CCCD / KYC", "03 · Thiết bị & địa chỉ IP", "04 · Tài khoản trung gian", "05 · Camera tại quầy / ATM"].map(
              (row, i) => (
                <g key={i} transform={`translate(150, ${126 + i * 44})`}>
                  <circle cx={12} cy={12} r={11} fill={pal.bgTint} stroke={pal.main} strokeWidth={2} />
                  <path d="M7 12 L11 16 L18 8" fill="none" stroke={pal.main} strokeWidth={2.4} strokeLinecap="round" />
                  <text x={36} y={18} fill="#CBD5E1" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                    {row}
                  </text>
                </g>
              )
            )}
            {/* Animated scanning lens */}
            <g transform={`translate(446, ${scanY})`}>
              <circle cx={0} cy={0} r={34} fill="rgba(6,9,17,0.7)" stroke={pal.main} strokeWidth={3.5} />
              <line x1={24} y1={24} x2={52} y2={52} stroke={pal.main} strokeWidth={6} strokeLinecap="round" />
            </g>
          </g>
        );
      }

      case "clock_alert": {
        const shakeX = Math.sin(frame * 0.9) * 3;
        return (
          <g>
            {/* Left analog clock at 09:14 */}
            <g transform="translate(196, 206)">
              <circle cx={0} cy={0} r={104} fill="#0A1120" stroke={LINE_STROKE} strokeWidth={2.6} />
              <circle cx={0} cy={0} r={90} fill="none" stroke={LINE_MUTED} strokeWidth={1.4} strokeDasharray="4 10" />
              {/* Hour hand pointing ~9 */}
              <line x1={0} y1={0} x2={-52} y2={-6} stroke={TEXT_PRIMARY} strokeWidth={5.5} strokeLinecap="round" />
              {/* Minute hand pointing ~14 */}
              <line x1={0} y1={0} x2={68} y2={-14} stroke={pal.main} strokeWidth={4} strokeLinecap="round" />
              <circle cx={0} cy={0} r={7} fill={pal.main} />
              <text x={0} y={142} textAnchor="middle" fill={pal.main} fontSize={28} fontWeight={900} fontFamily={FONT_FAMILY}>
                09:14 SÁNG
              </text>
            </g>

            {/* Right ringing phone alert */}
            <g transform={`translate(${434 + shakeX}, 206)`}>
              <circle cx={0} cy={0} r={88} fill={pal.bgTint} opacity={0.45 * pulse} />
              <circle cx={0} cy={0} r={62} fill="#0A1120" stroke={pal.main} strokeWidth={3} />
              <text x={0} y={12} textAnchor="middle" fill={pal.main} fontSize={36} fontWeight={900} fontFamily={FONT_FAMILY}>
                ☎
              </text>
              <text x={0} y={118} textAnchor="middle" fill={TEXT_PRIMARY} fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY}>
                SỐ LẠ GỌI TỚI
              </text>
            </g>
          </g>
        );
      }

      case "robot_economy": {
        return (
          <g>
            {/* Minimalist wireframe humanoid robot on left */}
            <g transform={`translate(112, ${72 + floatY * 0.5})`}>
              <rect x={32} y={18} width={88} height={68} rx={16} fill="#0A1120" stroke={pal.main} strokeWidth={2.6} />
              <circle cx={60} cy={52} r={8} fill={pal.main} />
              <circle cx={92} cy={52} r={8} fill={pal.main} />
              <line x1={76} y1={0} x2={76} y2={18} stroke={pal.main} strokeWidth={2.4} />
              <circle cx={76} cy={0} r={5} fill={pal.soft} />
              <rect x={16} y={98} width={120} height={128} rx={18} fill="#0A1120" stroke={LINE_STROKE} strokeWidth={2.4} />
              <rect x={44} y={128} width={64} height={42} rx={8} fill={pal.bgTint} stroke={pal.main} strokeWidth={1.8} />
              <text x={76} y={156} textAnchor="middle" fill={pal.soft} fontSize={20} fontWeight={900} fontFamily={FONT_FAMILY}>
                AI 24/7
              </text>
            </g>

            {/* Right: Productivity 100% vs Purchasing Power 0% gauges */}
            <g transform="translate(310, 96)">
              <rect x={0} y={0} width={268} height={102} rx={14} fill="#0A1120" stroke={pal.main} strokeWidth={2.2} />
              <text x={22} y={38} fill="#CBD5E1" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                NĂNG SUẤT NHÀ MÁY
              </text>
              <rect x={22} y={56} width={224} height={22} rx={8} fill="rgba(148,163,184,0.14)" />
              <rect x={22} y={56} width={224 * pop} height={22} rx={8} fill={pal.main} />

              <rect x={0} y={130} width={268} height={102} rx={14} fill="#0D101B" stroke="#FF4D5A" strokeWidth={2.2} />
              <text x={22} y={168} fill="#FDA4AF" fontSize={18} fontWeight={700} fontFamily={FONT_FAMILY}>
                SỨC MUA TIÊU DÙNG
              </text>
              <rect x={22} y={186} width={224} height={22} rx={8} fill="rgba(148,163,184,0.14)" />
              <rect x={22} y={186} width={24} height={22} rx={8} fill="#FF4D5A" />
            </g>
          </g>
        );
      }

      case "poll_cta": {
        const opts = calloutValue
          .split("|")
          .map((s) => s.trim())
          .filter(Boolean);
        const list = opts.length >= 2 ? opts : ["(1) PHƯƠNG ÁN 1", "(2) PHƯƠNG ÁN 2"];
        return (
          <g>
            <text x={310} y={84} textAnchor="middle" fill="#94A3B8" fontSize={20} fontWeight={700} fontFamily={FONT_FAMILY}>
              CHỌN PHE CỦA BẠN Ở BÌNH LUẬN
            </text>
            {list.slice(0, 3).map((opt, idx) => {
              const isHighlighted = idx === Math.floor((frame / 36) % list.length);
              const y = 112 + idx * 92;
              return (
                <g key={idx} transform={`translate(48, ${y})`}>
                  <rect
                    x={0}
                    y={0}
                    width={524}
                    height={72}
                    rx={16}
                    fill={isHighlighted ? pal.bgTint : "#0A1120"}
                    stroke={isHighlighted ? pal.main : LINE_STROKE}
                    strokeWidth={isHighlighted ? 3 : 1.8}
                  />
                  <text
                    x={262}
                    y={45}
                    textAnchor="middle"
                    fill={isHighlighted ? pal.soft : TEXT_PRIMARY}
                    fontSize={24}
                    fontWeight={900}
                    fontFamily={FONT_FAMILY}
                  >
                    {opt}
                  </text>
                </g>
              );
            })}
          </g>
        );
      }
    }
  };

  return (
    <div style={{ width, height, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <svg width={width} height={height - 76} viewBox="0 0 620 410" style={{ overflow: "visible" }}>
        {renderGraphic()}
      </svg>

      {/* Clean single-line callout badge strictly inside Safe Zone above horizon */}
      {calloutValue && visualType !== "poll_cta" ? (
        <div
          style={{
            marginTop: 6,
            padding: "10px 24px",
            borderRadius: 999,
            background: "rgba(10, 17, 32, 0.92)",
            border: `1.8px solid ${pal.border}`,
            boxShadow: `0 0 22px ${pal.glow}`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            maxWidth: "96%",
            fontFamily: FONT_FAMILY,
          }}
        >
          <span
            style={{
              fontSize: 22,
              fontWeight: 900,
              color: pal.soft,
              letterSpacing: "0.03em",
              textAlign: "center",
            }}
          >
            {calloutValue}
          </span>
          {calloutSub ? (
            <span
              style={{
                fontSize: 16,
                fontWeight: 400,
                color: "#CBD5E1",
                marginTop: 2,
                textAlign: "center",
              }}
            >
              {calloutSub}
            </span>
          ) : null}
        </div>
      ) : calloutSub && visualType === "poll_cta" ? (
        <div
          style={{
            marginTop: 8,
            padding: "10px 26px",
            borderRadius: 999,
            background: pal.main,
            color: "#060911",
            fontSize: 21,
            fontWeight: 900,
            fontFamily: FONT_FAMILY,
            boxShadow: `0 0 26px ${pal.glow}`,
          }}
        >
          {calloutSub}
        </div>
      ) : null}
    </div>
  );
};
