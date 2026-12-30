* ICS55
.subckt ics55_ldo vdd g vin en low out pg
Xinvp off en vdd vdd pmod3p3_lp w=3u l=0.5u nf=1 mr=1
Xinvn off en g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xdisable gate en vdd vdd pmod3p3_lp w=5u l=0.5u nf=1 mr=1
Xsleep bn off g g nmod3p3_lp w=2u l=1u nf=1 mr=1
XRbias_0 head bias_1 g re_ppo_sab_3t w=0.6u l=72u mr=1 flag_cc=1
XRbias_1 bias_1 bias_2 g re_ppo_sab_3t w=0.6u l=72u mr=1 flag_cc=1
XRbias_2 bias_2 bias_3 g re_ppo_sab_3t w=0.6u l=72u mr=1 flag_cc=1
XRbias_3 bias_3 bn g re_ppo_sab_3t w=0.6u l=72u mr=1 flag_cc=1
Xon head off vdd vdd pmod3p3_lp w=3u l=1u nf=1 mr=1
Xbias_ref bn bn g g nmod3p3_lp w=4u l=4u nf=1 mr=1
Xbias_out0 src bn g g nmod3p3_lp w=4u l=4u nf=1 mr=1
Xfast extra bn g g nmod3p3_lp w=8u l=4u nf=1 mr=1
Xlpp active low vdd vdd pmod3p3_lp w=3u l=0.5u nf=1 mr=1
Xlpn active low g g nmod3p3_lp w=1u l=0.5u nf=1 mr=1
Xlp src active extra g nmod3p3_lp w=8u l=0.5u nf=1 mr=1
Xdp0_p diode out src g nmod3p3_lp w=10u l=3u nf=1 mr=1
Xdp0_n gate vin src g nmod3p3_lp w=10u l=3u nf=1 mr=1
Xpm0_ref diode diode vdd vdd pmod3p3_lp w=8u l=4u nf=1 mr=1
Xpm0_out0 gate diode vdd vdd pmod3p3_lp w=8u l=4u nf=1 mr=1
Xdp1_p diode out src g nmod3p3_lp w=10u l=3u nf=1 mr=1
Xdp1_n gate vin src g nmod3p3_lp w=10u l=3u nf=1 mr=1
Xpm1_ref diode diode vdd vdd pmod3p3_lp w=8u l=4u nf=1 mr=1
Xpm1_out0 gate diode vdd vdd pmod3p3_lp w=8u l=4u nf=1 mr=1
Xpower0 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower1 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower2 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower3 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower4 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower5 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower6 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower7 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower8 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower9 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower10 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower11 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower12 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower13 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower14 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower15 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower16 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower17 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower18 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xpower19 out gate vdd vdd pmod3p3_lp w=20u l=0.5u nf=1 mr=1
Xsense isense gate vdd vdd pmod3p3_lp w=1u l=0.5u nf=1 mr=1
XRsense_0 isense g g re_ppo_sab_3t w=0.6u l=11u mr=1 flag_cc=1
Xclamp trip isense g g nmod3p3_lp w=2u l=1u nf=1 mr=1
Xlimit_ref trip trip vdd vdd pmod3p3_lp w=3u l=1u nf=1 mr=1
Xlimit_out0 gate trip vdd vdd pmod3p3_lp w=3u l=1u nf=1 mr=1
XRbleed_0 out bleed_1 g re_ppo_sab_3t w=0.6u l=50u mr=1 flag_cc=1
XRbleed_1 bleed_1 g g re_ppo_sab_3t w=0.6u l=50u mr=1 flag_cc=1
XRpgupper_0 vin pgref g re_ppo_sab_3t w=0.6u l=36u mr=1 flag_cc=1
XRpglower_0 pgref pglower_1 g re_ppo_sab_3t w=0.6u l=120u mr=1 flag_cc=1
XRpglower_1 pglower_1 pglower_2 g re_ppo_sab_3t w=0.6u l=120u mr=1 flag_cc=1
XRpglower_2 pglower_2 pglower_3 g re_ppo_sab_3t w=0.6u l=120u mr=1 flag_cc=1
XRpglower_3 pglower_3 g g re_ppo_sab_3t w=0.6u l=120u mr=1 flag_cc=1
Xpg_disn pg_enb en g g nmod3p3_lp w=2u l=0.5u nf=1 mr=1
Xpg_disp pg_enb en vdd vdd pmod3p3_lp w=4u l=0.5u nf=1 mr=1
Xpg_bias_ref pg_bp pg_bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
Xpg_bias_out0 pg_tail pg_bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
Xpg_bias_out1 pg_tail pg_bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
Xpg_Rbias_0 pg_bp pg_bias_1 g re_ppo_sab_3t w=0.6u l=125u mr=1 flag_cc=1
Xpg_Rbias_1 pg_bias_1 pg_bias_2 g re_ppo_sab_3t w=0.6u l=125u mr=1 flag_cc=1
Xpg_Rbias_2 pg_bias_2 pg_bias_3 g re_ppo_sab_3t w=0.6u l=125u mr=1 flag_cc=1
Xpg_Rbias_3 pg_bias_3 pg_bias_4 g re_ppo_sab_3t w=0.6u l=125u mr=1 flag_cc=1
Xpg_Rbias_4 pg_bias_4 pg_bias_5 g re_ppo_sab_3t w=0.6u l=125u mr=1 flag_cc=1
Xpg_Rbias_5 pg_bias_5 pg_foot g re_ppo_sab_3t w=0.6u l=125u mr=1 flag_cc=1
Xpg_enable pg_foot en g g nmod3p3_lp w=3u l=1u nf=1 mr=1
Xpg_sleep pg_bp en vdd vdd pmod3p3_lp w=2u l=1u nf=1 mr=1
Xpg_dp0_p pg_diode out pg_tail vdd pmod3p3_lp w=10u l=4u nf=1 mr=1
Xpg_dp0_n pg_amp pgref pg_tail vdd pmod3p3_lp w=10u l=4u nf=1 mr=1
Xpg_nm0_ref pg_diode pg_diode g g nmod3p3_lp w=10u l=6u nf=1 mr=1
Xpg_nm0_out0 pg_amp pg_diode g g nmod3p3_lp w=10u l=6u nf=1 mr=1
Xpg_dp1_p pg_diode out pg_tail vdd pmod3p3_lp w=10u l=4u nf=1 mr=1
Xpg_dp1_n pg_amp pgref pg_tail vdd pmod3p3_lp w=10u l=4u nf=1 mr=1
Xpg_nm1_ref pg_diode pg_diode g g nmod3p3_lp w=10u l=6u nf=1 mr=1
Xpg_nm1_out0 pg_amp pg_diode g g nmod3p3_lp w=10u l=6u nf=1 mr=1
Xpg_upsw pg_up pg_pos pg_fb g nmod3p3_lp w=1u l=1u nf=1 mr=1
Xpg_upfb pg_diode pg_diode pg_up g nmod3p3_lp w=1u l=6u nf=1 mr=1
Xpg_dnsw pg_dn pg_negative pg_fb g nmod3p3_lp w=1u l=1u nf=1 mr=1
Xpg_dnfb pg_amp pg_diode pg_dn g nmod3p3_lp w=1u l=6u nf=1 mr=1
Xpg_hyst pg_fb vdd g g nmod3p3_lp w=4u l=1u nf=1 mr=1
Xpg_clear pg_amp pg_enb g g nmod3p3_lp w=1u l=1u nf=1 mr=1
Xpg_pre pg_negative pg_bp vdd vdd pmod3p3_lp w=4u l=4u nf=1 mr=1
Xpg_gain pg_negative pg_amp g g nmod3p3_lp w=10u l=6u nf=1 mr=1
Xpg_reset pg_negative en vdd vdd pmod3p3_lp w=2u l=1u nf=1 mr=1
Xpg_stagen pg_pos pg_negative g g nmod3p3_lp w=2u l=0.5u nf=1 mr=1
Xpg_stagep pg_pos pg_negative vdd vdd pmod3p3_lp w=4u l=0.5u nf=1 mr=1
Xpg_invn pg_neg pg_pos g g nmod3p3_lp w=2u l=0.5u nf=1 mr=1
Xpg_invp pg_neg pg_pos vdd vdd pmod3p3_lp w=4u l=0.5u nf=1 mr=1
Xpg_bufn pg pg_neg g g nmod3p3_lp w=2u l=0.5u nf=1 mr=1
Xpg_bufp pg pg_neg vdd vdd pmod3p3_lp w=4u l=0.5u nf=1 mr=1
.ends ics55_ldo
