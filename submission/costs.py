K,H=24,1143
from math import comb
from functools import cache,reduce
from collections import defaultdict,Counter
from operator import and_,or_,xor
from itertools import combinations,product
from fractions import Fraction
from base64 import b85decode
import sys,json
# Original row representatives in base85, four-byte colex rank and destination.
def expand():
 E=[j for j in range(1024) if j.bit_count()==2]
 A=[j for j in range(1024) if j.bit_count() in (1,2)]
 raw=b85decode(
  b"N8aZF`Kf;b$`lp^`tEW8fo~54K>J4kH+VGwjBYgmbZRvKZk-YUO|2UMzu<@hikr>>U+iE2y8Si)qWd%e4tX^Iwz@O`g>M`HaKAJFROMj+>w+}^"
  b";A%Ah)6Fyhq8TUva7$<a+`lvcOsaDL%3*5&caKT{PYE{wb9*%a6?QcM_ZCV3#1u#Xpi46VPn6aH5Uq0qT!-obbvCyHQ^+0!p0w5hy3N)BT9+OK"
  b"a<0_@UbEE!dfdMQFYy%wNLWq-KwVP<;N{f;-N}0b!e_q&1S1awsF!a8)Btk=dF^`wND~$WIpYxo|3+B@`tNW8zg~y}N}_TC6ryqhW0!IQ1ybe#"
  b"{ZZxts8EmrO=DRDaC6oHZXf0Wo<`{bnAzt61P|2#NS)OIU24|>e!IT|qBzn4vX9FF5|P#clD=;N{*vecJ>Q4|lr-l7Rgz)@)?<JIy))+l_|xJ6"
  b"P3~C(aDdwZi)z&Yj$zdSLh8i<yRh2<Hrsmw&8^h|X>rv7x`Sc^z8}>AAcSHAX06TvswLI|l&aMMj;GZDE^gETkYLdPbD?qq>Uh-wP#)6(Y9Gu2"
  b"(PDf8VEC2+*9E8pU~kp|RqJ^H(*J`2E|I4L<>Y$;m$QfgE%j{yCHis!$<@^Xde?jcBj$|(e}K*bre+@mCvF}A^F)UNE?qVR+dkF-i60dKRj=a#"
  b"4U!xIp|0BjSb5a}&vxJeqY&l+SF~~h$?DVrbQ0A8W7Q7<{Uzi9bFz*Bln>zn-^~>S;Dgiwm89hX74gCW65w3}%L~;3VFJ|w6oEqlGHl=gFn81e"
  b"8;unK4X)7vt0Te#<$%`#C4bcbumRiv(9GrmMk|m3AG6m0BFfGI(T~vq_JZaC)RpuAjE~g;(EvjMP;%e_O%&k)6@B3WB!|@j8H3CLfNsnI9X8?t"
  b"$OhH{ux-Nuo2S(Qf6mhZ8J2Pa2_4e`eVWw)4&uoH)VcEjWX040VC4`2X?4Q^HO<ojWX)j%1gjANRTSa@6sFYy>v+@w1|H%8@^aMyWUO)m7w%aD"
  b"!)MF^7y7~hSzgQm$tf8DvUZRGk;Bsg_#bZrzh}z<Pt&9TNruw^{-F^8B}&2poUYdZG;!4d0P@iR#bMO}#}DQKd5+ZqkUZ4^M4#pX(we~mky*<D"
  b"O{vuZ8y3|8L>tQimEFYwS!C4#Ids(lvK`C;dKJ|H3U0IkMiLPLJ}b`w(2BGHDht&CB&tCH^(NK<OFPv8tH8?v?QGQnKF`4csD-ov`P|C^oea_e"
  b"*jmd0Wq`o}6cQ`|$`C97bqpr}D+?z8VA~D=7TOK~-HB`g&@<lv;!o88JOI@JvN+WNc07;)4}cK?V5)BcScDM)QmJPG`R<qiJKtRcc~sT`BxaBS"
  b"Lq&fAu)tveoN3try-J4yA|Vd}^HVhdWm+`=DePbX*R5Xwhg>xPp{-v4Ttd|V6@(Q51A#RF8mue;UH23L8yjB$MPn=g4fHbr<f|+I8bLDvUi&rx"
  b"6oNGXgnTssjA%6gu$3DC__$#JQCu|uX}@6rx==L$!dNT-#6mRyh`lrbsPPg2BBL|_A?^_XOtxSE0<~ZOsgN`PhUGK>vGFqi01sXOj7Kv7wAmT}"
  b"5i&CXygoAkj@KFh>n}3^48;WiJ``U7*WEGz^b%hHgUT`hV-GR_`1dgY+lv|j6FVCOZ8{PJ?Vu3>v=Qb3%ZXwGVo}}zVNe(Wl|UB(tlHE8i)h&Z"
  b"hierC!{u26ZLp02vl!I@b0^sV|8eO7Uu@(7S5z4RxQP(~e&vk;+)dU2B%P)JO&^i~+XayT2lw6p7!nTwT2a{mzui~^*KE=Ny%G-rLhQ%^t{lSw"
  b"sU?B|$C=ati;x@va}&)0B^uQM1%uQ9oxi97_Ws@ghTg~l1_RXr2-<c7v?!1PVkCkAkA>m^*W!!<Y@ZPU6<M4C*c%rCkNV#L6^GXWyMfmMn2Xl|"
  b"7Z=R|u#(#WHt^s9?t&Wu6Yf|8Q#HW=t~9{_Id2yMF~DO3Hv!-PJ$cpvWF&tA3TN2>U(S01J}A}!iOwAX*B;^lrD+ubVvZF7`V`^;3K?Sq0}avv"
  b"%qq?S*TLTa2?=xq1a{T|6j9~@Z&2m|1#s2@15@S!@pRS!oEy&pJCN1^IZMC;3~JH<W1@5e&#DmtfhNEM=sd##)_CXv5*OwHZL@y@PuSD}gd^4g"
  b"Gk*~QD?-%)10vP|PRbAgIpWm;l;PC@1&Cq;W}U$Sof6^!wG`$7S_F{*zD8LC;o8jsfIrd!lsSw7EHA?W;at`M%vja|X<F0)#%~q@*2HE3^QjR5"
  b"mbKUbyZ*8OR#DjiqpjEgKjX*&`I*51Z_$tdtjM+lYdF#XfF+~=V4)2J=M8%Tre);;nV@h1W=)6!m(1n?c{&mVHG$RvLepyjHy!5zbfpmi>?zd&"
  b"8TF6=UopP{>(90WD8I-7{$$qyC|P6!9*oujDf!g_j~wR#&*#+v6NV81`rY9HpWfjC7Jk(M7kJeH-iFr!A{o^IYlqeW+yq(!{%qC(Elkn@8cWgv"
  b"E=JM;TUycq;{($H{o`2!a!t(v#nf>EoaAo-jh$-&2+|b<s9(SVM)_p|k*JOVGgc1)vC*~zgYSs~(8OT_d_L3x1IZNxbxnu@`!k0EVqk9qJ(Y3-"
  b"PtVQ)&X8#W<GBw3c~Im5qS3Ykd_tE2`tgDReEf0)p7?SD2|>~U?2lsu1ejw3qE}-BYfobXvbSLah_7J-oabEwzz1{#9cI=56;e|JtszhYdks(n"
  b"zO-Efghx&THD%WUOR(kvefQ-7Cz9v^$FR)<aj)9}Lfqj2CfMKsOGv{3m!{JJhE+EN`OD@3)UD0|+N^T}{@djN!HU-bY2eWT-oDWR7jwY@7^lbq"
  b"Cd}ah{9)h$D-gf|olwpJ+tbhi9L>Q2zlF~MbKAuM+oIJ0NU;+DiB=o|KUQ!7>a5fOEFj_msfA(#q2XBrpDxz{IGt|;Qlg0hjgZs<2;;~B-s*A#"
  b"3v}uM@d^_GVWxQjAZMQedN$SpZF1QFsIuk(6vO2KIx*D&wR#@`>we?`iHz0(r4iQw*5c;@su0!z>B!Xqw$zpZ3O<to-;ZMhDu-eNkXK^^h$+?q"
  b"MXb~TWhmDH9UO`RUF%r`k{nC}3pU~b2lmwgs8!Yh6?E1Cr~c*vbQ8k?>{-JBLN3+;TzS<2^#0TVDb~~h4+#?hjW!zuibZAu2JmtN(2>CbY!l`I"
  b"ehE<n1vAY7=;g@)a&gQ7F|f`7Id;qeW%<7WwG7t*lp%rv;w{4gB-Pac7LnEg_CeJF>3tCaQT$;5&i7#ebqF^AN~|^j$EP*`&bTxHvY#{n6LQP}"
  b"rD#|KcyH7JB5rj7Mi(dm<FS7NCsyMD0rS-X5E|wIU_`(H=~Bx9>{`qLO?_em9V(vz2LY1-iM!hY@Ri#E?PcTv5Px|AOo$r+%o4)^H0{*^O*tL`"
  b"37f$IM_9`NT3^%wp(WJ;Z!*6D2Z_%Cf$CWUD16%iS<21<McG*c-<8_|;riYH#Agu!AYtGEODoX<oYdI>fZ5Lh+t|+m74yXb50TaZ0y)+JlRwn~"
  b"UM|uBjVaFon(Ea7P~E}-GFR0A5HZgIw~^lf$Xm<-WO-o&Chd>_ygt<d?ugF;uVWDbU-QiYc;eUqPZZAqIabyIc%6I#lPT5#hKXVWcxBcA+g{cI"
  b"+3nQ<u1Hw}qSem<$c<tH=4Ipo+Qi`jKTOpDKt|O8xjWSXVlUYMC_dH!m_*M3@JiJHg2~PSS2hv^1J=R;|HCN+>3tsrYdGft>NOGs@cq>RZ?$j%"
  b"DT3Dl++rUA)E2@6wYa|nE|ty$5{1A6zI4C?&??UXvejb)w_;-hLfc~l#$sawyJBMlNQGhph4EPf5Dm})NwsSN=uwCQ?3;`Nf9Ze%OYCz3T%^?j"
  b"a%^$}GAh;qSrgg-XgKEqVB*LDrWfJ?K;c;f_!r^<6<XE-@K@FW271f^GIq=XUEI|HD;m`S{u1T^p~2w+BF(k~<`CimF?i?!1G44;K>y<bydmNN"
  b"fg9ohts&w8LI&3XJAvc@-XGQhE8yh;BjDu$n;zBylit+<ViV2*d<W10SBKXD7e~?ooC4DUgL~Tn7%bKS!&w{w5+4@<J#*s$m~!I*qw>!IG$7Xj"
  b"eMrv%aT0U`)#TU!TpUaTV`1b0HGSRyu;$ePNG8?+;$GGPw_nx)llavE=4I9a^^Vp7E-cmo);rb#XDZJDz3<fl?K;l^%tzJ%{Ug=^LQT>DPL5*("
  b"x$ANRIy%(>Did=8LwREZd4<3M>LS(wQsdPDiR0A)NDtKkGJMqm_hZ%oj<D1Lg!a<`jEvR++PBvLI(AtDm33JIO-<DReSXyee<ala?Gs1<T~*cr"
  b"gb&UE-g?^siTmCFOU<MJUuYEpm4spgM&^(JE7_0$RNx!{fT0@zwO-T#v9wGB$o*vku}#?kmxR>;s_xYRbV=0#j6xd#!hd4}K!U&l&(aS8cZt*i"
  b"_>9#7%++E8WvW>NX{uQRmxp2lDWT&56pvy9n5KyW1@wsmF74F;S?<pPe$5pGmwsXc8k4~R8IEHE1chP)O)J>|S7Z?Zan@o3PJm(qKj72>C1V~0"
  b"Zppy|OHfb)_}OCvcjt2gUFUNGLs7s1|1Zx0oZ-R&5E&K(K1jd;Qv|>R;DurXe1>8JNsnR!;fmG)ZMb6t40&S%q_|@PI&;<m>2=frcGhA8+NW6q"
  b"HK$nv+oN*;SzBuW|3qj228l`lW%@?|X{0m&Y{dxx;7Qd1C3)2W>iu>D8{%~X@y2um?hSMU@>pa8)EHv}#eNY1It!5i(1BtDa(`k2rUY68$lX~3"
  b"yM1B<Z)jKp(jeCXV*Ta;$KvM!i_7K#{><h9!T56mjx6Q@X(QwTDO%D2Hm%VCgn`!q9Z1pvsXo#HfN0hMW<<{cFa_5E-8Rnw`6<r<nM2|Mmle$c"
  b"W_Z>C+GN%N&+pX%cw*K8`{2m|%TLw;SBKRB)q>Rl271*2<L|=()>+j7FG$q^+c(t#Ee_QI6i(Iw%ctW3f|?uvfM6T|8j2DC^rqth>;sVicJa~y"
  b"@8Q`1=qTm^sXpQXJOASWONh(^F3RcwlcDMXCWq<)N-);}KS${SUJ&R3sD#!5%~Iw8-caTNIZ);SvR{w^Hx}jr3|!;^z6#?3*@of)u{PoX#WCUm"
  b"pS{}wyL8q8DsR>S&u`WN$ZXaDYYG_w1?ANNUqBZDD6`c8m#x(Sc>NLpFO22^#PrYudh^f&mO$wNzdz{#wf}7cwJqlX-Yn+<I*7CZ@P@Pje5Bg}"
  b"RG-@cbwbtwOd!?)1_IUr0pHaDkGBy3I50N^R4_IKw4TocW9lgcLfF9r&UMxS409O)&yv;wGkfF#rf1{<`z^u)d)#mXyph%cClkN}5@qB8-NU#8"
  b"Yg)AfE9hebdzfwm`ng&Ievx7WcI{aMZD&>kbmfQw!>NA)ej|MXrK5WShUI$#aY=ImenE2rTg2r7Z}HLr*@+hcxgh2N@ap6NOk(5#xL@P}&r;+8"
  b"_)+8mrGnxCmV)8|po8K8`-0*DxhmHI?myxIARXcX7eC?wJ4)dJwC3aif2`X9PL|sN7na)rb&b{mhKtq#ra9IDUo_VNt6bIrh%?s#KsD(B0QuDc"
  b"Un1uL1VI-84JFnA&X3jsI<eIOnoHFIfu<1wu13`X&_dM#-xbgS-uTY}M|0T#4O7_wA8y$Ibc?e9RWi>3!s#gl03RR(c&yt28N##!o<`yUrFRbm"
  b"OU@Mpi?ekBzorcYNrDvw8#l}Y1WDBZADC|e&L|HA;r<i>OG?!MWBB0#YPk&r9lo;z)4a0-usFB@X*ak5KESF00`Y?Z@`N-5e96HB9q$?e!^*(}"
  b"usi1g+<bijfgUvk77yP57LB+AzsFDm_b%B0H5w5C*do>et>)DMYJJrKX#Uj!a`T-52cee%x%8a@-yc>34aU>~$P91+eH<47$$7s6tKt{|Ky1GQ"
  b"e@7JoSb!A-)8W_v^gNsajNsS+>S1gFBV}v>PaDYrNiOCAyZjUZbtu*V3R~9z$^d2pBt_H#lU>6BsDm^FN7~B+?zL+I#MR3K@Zf0zz1_|MaRO=r"
  b"y{K{m=tX}530`{w%!{}KPy2%bJ}2M+Gi4D0IE&W-FZ^=?iWqbPYX5TrXk~~3hqBcH2Qb+Hq%h9`l}y$F?4oM{ZQF4Ik?Pd}5p>o8Ik05{N7-=#"
  b"AQlk;@j}u82NZMy*QbdB-<KN%7dOlUm6jU>%{9yeK7bkl4?7zKLSEhgj5ZqtAkel0+Us)yk5S42zTMaW>78!@&28WT8SxbaEg8uH()+>zK(W;U"
  b"Hb&I|prVKZ>NpYv`^UBeU9*1z_$`eB{!@qo!!3;hjhw*&X3ug0pq^_1Y<ji>pVD#yB6+q0*lOwl5p?PSgrCm?PoK{N%xdZZf@$gjKoiOVi=WQ}"
  b"`*Z36Odd4^-3#9UmG;O1quJ*HH}}W^2^_-#;~B#Nb{4|{uMyS&m~_Db(S5-Iy$`?vr`x^(8%>M?+H}<cW{1}S;$`FkYGLF7rn=MtUt#0{md_Og"
  b"(2rvSN1o3E^d2AtNTOo{&NAWwNK5GfBG9%2D3ibgB8kic;FlW&J;lNSO#ajXE=#}z`AWb8h8M#D9Xi7ShF4<)ayaJ!i<!XzJ1D>baVEe6{zB9N"
  b"JSM;cFO_2h$}ztI3&_F&8;Q&VAehww=7`J#?I+R!quzT0tuD_2Iz|!%BAL_y;}*{W{Fc-K;N-pm7`(p&1Gv8fgCuYQ!}$>e$YNvzlZ|2nTPV^2"
  b"+9c5d9$3`@?~lL(svRH%lVW58K<ilph!@WR?jF+taedVRcXibP7&puVYTMBPa68fg;Yrm2Wa?Q1YD&@p{3O)@eM`~-MW1s6ndeyp5TA1cXh+fk"
  b"V(EYai`vlvspirFp#J6oEuC)zL|V)NyN=NVP9%K-!&b`yhK|t#86<rIm)Yk5&7yPz3z60Vh>X?&Z4z_?0^4H)-GbHu#^UDz`7Lt-3Ut;1(QwuQ"
  b"(<^fVw(N5PAYRr1nFn(N^agVSQHs|A{n5_>D(KPyW?9w&f=7n}7EW3NqJ-iB3l@6<3VCA#^vq!c5iHgL7F1&cA}ZDatmf4LOH^Y6eJR!fHKV5k"
  b"@Kj?1ce2$1{wmf1#C;zG+fPsfoEXCa9_`futd*w&59Wvh<;B7QgD}4VpYGKGM$fhb8X6V^7ar3Ag#^<93+q_}FX~wXg5X&Ln>up>;o?~Xm*iOk"
  b"mm%T-yCC8L@Ezg-xG?7dTpQv6f%S<31>@BLJmOgc-YBL6og&r&P2gDrlqaSGT_SJ-!`g8IXVzi^oc`tkv{Hxyh?Btqp^IVziiBbVM2TVpdxl~I"
  b"+s}IfQ+(9{$n1Lp<4C{(Y>Q$8Wcc9$QF+w?>4sths~zS6<9O8pH$>tAK;zW`dn45W9DLOQU_;^okLh~?h}z)+pmFK}r_NOa6HDm<v@quZ@|bA?"
  b"-7n_>T?KOk69jVuLTYsZi>K8A*&ycuSlE^Uw5HVoGS-#>|1rM-mdxe>*)P8VkLczB?Z)K+)_#xyC+Lg<(;wymaqw~jJUoyAjRtcAAr<BUvo4SU"
  b"d=%yZfa`JtD;wqkp&aG`AO7V5Ig8~1wC3djl#1m6+=%4?TZiQVMEB(ZEuV}6<-v{t^#gMQt!3l^Dq-XS-iOQszER`>VEEwyY5`^f-X($oiTB|F"
  b"l>XxZx~Ag+j$X_Gk*DJUXk5$zuzz_0z0TtSGw;g->Fvt{ih|++G)_|k-9F+0V;JHAN`2u0*b7ku0DR#AvI$WG?3-@`NE_k-+b7}yA{pWVbc)si"
  b"gdb1?3LN4ACaP}%I2qyr1LcSUT>wx6xc^TBVR_&I6aP;GE*s(j_7UO%rT$L?8X4jN7kJ<Su9|NF$^B0Qbr9kKB>hhVAI9MU*L2kZnN^4aI8|%`"
  b"{^H>QCgI=#LDOpi)iF#1FfmL6_Tu3IptIot!q?#e-Xlx{pQ_;j!hzrcT_Q{aXsY1>;kIi5kyVHSm$hpFYg32<2P<R)Oc%`o1XLdZJ1N%zK7iK&"
  b"$7k08%8%9oQ;gODY{|g`aEjIehG=gB5{nxFzJ1mKYJt`PZ~)Z-?1&oy)pOPXoN(3w4rSH>Bv;k}dPLL#@5~wju2j|mT8d!<4I_O5omSQX_*m8f"
  b"6H(Ry(R^V8Zcx?%Q%J}GO@0~yI9b*Kl26tF2}j5Q;(B2Nw^!ByJ$hjSe@@l`{y5eF0xs48!;NDD_AJ%`$tu<Xo!X=T?J3p)aOtD~u#D6J^c&Uz"
  b"UL@85a1+)6OC#0+JlVnlMhn&fksj6o$|2SPK_Auus*Pg<Tp`v0g7?({0)@Z>kNDLAYVOqmXgH(*>Fm`3HOCJDRqE9N!Bb-ca_H3ocjnarQ3SvP"
  b"T-?<G@8i`0*wfVk{L<9{aL^S5BHq;j;^Nf-Zp{@0*Sfz0ecjaoO3oDo0OHjFjk&)ATjA9KvADkjLbBBX39r=wd!y9>f&UZ%C(#uIQl!-Zij~y?"
  b"0nZf#Db->FC>_-ST^-c{R)^IA21jNBb4=9%k4n`6Xe-qLm8}s0;6!EurPtH}x`1K>Z>13d-$~U06@X#`{Ls_^S=i+PI!V<5o=VjL%YI@5vd`23"
  b"mP*wD{qp4j+j`Xj#h79PyTQ}}V@TBj{u$K)yNO~0>b2AXw22V`z<AXGbVk(y4z<()*oYAU&v?}VX|&V<&qdV%$9UBNUWZ}>R!7wV-gngj=(5xS"
  b"Wk=NkL$cHXT}RacIE7*Z%XZZP`DYOU`G{fzFO<{)m^l&z(`69>e=^kpA~4kf>1@>jv@g{GjxE&z>0{LaW?$6---u!ZFJ06DI1kkUFJILG)-BHg"
  b"xIWbZhicUUzJ_8030u?wVGh*+k3ZD`FmcrZe>>FyL>LhPO1;wo8xGI`=&{KGq=Lx-?n2T5lkal^EC1dAuJg|U7edkjZS8Xc1^wOtgyhHp7w^&m"
  b"7_i6zG=1IxEMUk11@F=U582NFK3Z4<hhNA6;_1=>q)u1^a^TMa>DJEyjMUEo>`Yh#)L`BK3PV@}*457eb?tKklTI51--piuvY65V?1;|+Bih9Q"
  b";0;;>T?twP;Y!j04m!^PvfNn%jX2K%WNg_0<5R-{A4<{z1IW$+=r_*+U`f&e8f)1AnNq_6t_sot@<`GFz4TcFqC~?1v*lR>*GAF--bT^^eKgMj"
  b"=0?&1*fY-o&o#pVP({)K6E@EQ;zZH`L^00+moM1>(9pI6aV^;Zs?N3p+~ipU-uc1-vEo?+xc9;VVjj-{JRHvf05Z}6eJ#=f*W_6Poh{D+MlI3-"
  b"W-ZSFo;cD0w&Ga>bS}>U@ZG`zFl)>KY%kIQJuc4yM?ca5Eh^6e2;$fPAkh^B1S`)0%i>uBgip=^cOcFI*|*mKVB66FtR2n)EuFyuDxA&%vZYxA"
  b"nVP`?iQ3TtjjUM%s+hq68`{wUbC|&a`lDF`Qrgi0wL8oKWYW<Aa(lr63)ayAN-@y^_xsKPe=gAhAp6b%)UDA05p-Dty-&aaOA5>Z{jAXe$8uQ%"
  b"mrcL{bP3D>eQ{X>aZA7f#0=2^^F~<%AIi=FsYO`>CBCx*+q|;_6gwLPbb1;AB)+o)+Pt#^kTx3xhpgKH_?6oM5s6|0or2;4|A@~4irV1;Lx{8i"
  b"#s6&s`G&Lsd;V<$LWr~hELWTXug+Bi_=dCr;#HghWzAIsL5Q>gD_5KWlWTPW_lC3q;Z>XgNosWgRmRl;6dd9KEFR_o4in-59$MA`h7d{sx8n%_"
  b"lxuYXN@{fhEmxcY<5ipiHB!g{uv{qwdR!?4X<I1-R0=2r{}w0&E(j<D4<8@|#T_67OlBVhCS)H3NGKo#%Y7dNjh80`T?`%s2<jUI(&-xn&wU>R"
  b"Pva2;1>z9|PHl1m4Y?@<SC=OQ?z+DN$hf})ykZ^%mS7$PlVBbMxndp!e|ok9HF>rJ6AK;$&%m?;Rr{_300^%GFZr$md5g^hX4JO>5#hH3K+?AZ"
  b"5;YG5s&@|ri6;*Pgmn)D4>b=2b14r5h9?gMi46|~mLd-X{Kypqx*-n)YrMY$MY_KOmL(4aFRBd$-zE<P#rY8g@yHbfwYm)iYq<>sJt+?aes$FW"
  b"38)POm?#ef<E0G*5IY+Lu{9e6VdiZE94Ep9jmp6TqtaFbO-*wH159%Row>gQdK$t5R2aeoc*|h}(73+?QpsThpKHGZRcgNjM^e87wjCe@qw!e-"
  b"yPaACJZx73Aem4D35!?*3CA7;wMAJ2_~cmwTc2|S(&AYIC7*KxzT8;@!QfZ}KhU-Vo8DLhRBFEikh#ADLf_Z`ool}XJ}A}zp~$ua25eUYS<zMl"
  b"Q?*qCD>b(RdRWo{<4;fn`^;ejy-iR9)yiQ5xlK?5-%n5jl#UeyVTxe`nAlhY3xO2`*nD9F?t&ErIZRLkT!0k>5`Ps0T7VS<5q}i~HG35VTewUE"
  b"XyI4`HMUFxLf=>ezlm4_#(-i2v$sqGjkQbz>xg0l#fD-7yowP7VfIM_TDVLD;!jWm1;tDQJM>8dG`36wyiHI8NDWW}zyD7I>X=XiimyxqhE{U}"
  b"FXg8Lw?|L|3FD^&tMSVNRA;{fcxJx?&L6e|s2#Qg^dYtb-%Q>BlStkGBcGfBc<Pb?^W%5{7?_6w6|rRk_fd!f@|A}IX-<p+A5Dw`9!iV?S+l<b"
  b"vL|u^crS+nH?w~Nt+9UsZRvmln__$dl3XbSTwEyxmg#!}KtyH&r`~%45hHy9O2v8tMH71h0K|F%4mo!MahzHM&}82L)2QA673PQnOXi3If(Lg3"
  b"YV>jf7Ra^(K1;v@otLKr#>ch;2ri8ROrLWD7N2tiE$EB_E+l^fQz&u*W9W<mc`9-OzS436o(XaS&Na*f92|-QsP~BiYR_^4$J%iM?c8w!=q8N<"
  b"vL=lJY3YChx7l(65F>p80`7AHx9oEQk)?71mX;d?3TJNuy6kfT5)&2#Wgv0_^je7mYW{8lj3#OV2qB3A_8^G@@*s%<<r8lLpE`2_*DG@Z{Vj6>"
  b"2jz$YPv(dMF-U0wES6~k=SFD)VhYRw0cLUnz~OQNN3e1NW#L!@Ki^mbgQao;Y~f`Bkl<wkF#K}@q0({!+_Pl@-c*PJ{PA%D091$q|5JzpC|JM)"
  b"-hs>myxXS(B3Qr!2HmFv<I`mVvwNol^E_q(J3eLt@jPY%(k+bw3`b@HHod0<od}HrcN1>{SGY_AF}6$tZvkckN&jU6ZUJTj!WVA>NdIL5SNCNC"
  b"couI0<d3HVz>uc{CclgVGZv-;4HTvWuNiLw?#N{V8N9y(qMeKaSs11R)3tU3owarYC~@fl@}hJD>Y{W5yrOgiw4!taUQ6i#G4Y%MogtS20LSG4"
  b"Mp&o;CEJz(=~bu!$k>(ve-GCIw#DTEQzGU8OCsh0J1pq|^9OSSS{dg7<{st&-X7)wMh9~Py$5pxni}Q-$Q|YZk{ad#5C?Mu`Rj86%K~!)!vb>y"
  b"l>&1EjRJE6Ssms9GaKds2WI2}gkj_XQk`!DRiDoT!BOM^j%n%vS=i?R&n312<TBy`Yg^<2sT<+}d@bhzW$bbR^f2iG6CURQ1vYR2<W_J2WqsiR"
  b"V8P%47B=Dmt0;m2P9}l@*J0KHfUV{M8+_pbbz$TI-7?|<`NrV^<t63;J0Ri#xC4j+s~q706&~UNs2bt{I;G_S7p>s|C>Y@ZXO`sw!N$S?B;4Tv"
  b"xAEWsQ0rL(3h~PWZ|YeC`IY4Xb#CPWs%zx|lI_a@G1+zlsupPj?l9y5juvSH>6P07;Fa3}r!V9IxwUo!kuKx`gSB=8h_2fK6a97r?P6pDYF=am"
  b"R*KgFNQc(}Sr%ynw_;=i*kWV@G+tx_OkQLIb06aYFM`(rY>L+b(ID3W>5JC^Q#02Av~t%0j<j_HEQ{9xinMhD$zo&!lwxE9L3o1!qL&;2l!n#;"
  b"Cv4UM;87m|09Doj`Bc^c&(`MwE>|1@IXN2vDIVhiuF~QGTPx%NS{NGv^;I7M;LaKWSQpI!xmMNz8pd=3bQWm?Ek4!(MB#M<Qa^(MK0iVMLOdA("
  b"F8Ub(fTPs`@faTgTb$bg7lhjZgelem`jguMthi$XKPuJ%*rId;_7v6uqM~#Ix+2yAH_6rkTsq<bIWNBfFB0Mbof2aMzPMup^tfXKPfW=HwLjtk"
  b"y8nU!ih4o;Jt`Lg<_s7CN~0J7S=k-|Gn^O!gQ432Rg>ER8F^y^qGDtN%2Z<mvxC<Gk2=-?x>?o%Y}3^Nc`VlfKK#`I)iu@ukkZuweaqDWK9yqw"
  b"bd_TRIhA7r<A53g1rXK&;V<U_xTe(s)S`3)Yn5XIPfO_mo}zREHI-unEPT}gIZ)OCs~KYhF`RD!T8GsEM=I6<GO~38coK92Resk2F0yq4%4F36"
  b"!XnlI=~~qRU-H5MKMm3W3s=<vBGT0X>Rr_VbhJSMVz3bb%gP!7Qn*0@NQn^vFSZc@d6yUgDay_PB(fF(gMHNj`FGU;Zh6%K8z<KR91wH^VJ6lA"
  b"sEc9)LrT&C?sU}w;Dyxzb|_>6*tlZ@-ag_1k)#m;(kf&F4qev)!<%mbrfSsz^wGcpONn9wh0bdMl`z!-k6zUQAzsx1Z!XmV1D(zRhJG3WMTTMn"
  b"X{zA?|5(-m&_&e&x)jX;WwF))Jss5nPi*A@tOC^mh5*$81BJi?f_mWrssPmiPkrG5O?}}30es;BngZ1UgZR_|OMT%11pw6nM>N0#JT$-q2ur{N"
  b"e@oQ?d?vsH>^IK=E>YG2W8c&P7G7ind>ZBf5M0&)=}FZA4(ZeZHPO@oJP*|Y<4M&4FxcS%J!#ef_Hfn#VrbR@cHOoE6;)#cRf^XEY3X|cW#ZHU"
  b"NJrHH-&A7*3eL6znB3F>EydIUqO{Zjguc`PS+mpuMkc@m)J4?+OQ{h7eH7*a?1;<*W?|$3jrZXJcSF?ymqOJ6n?ltAvPFLaX_3?cnL^b8FqG5*"
  b"uY_U)#E4=8kP_7arQUl2Rddt<SnAXPo5j=tC*IWoi>})Nwd~XZA6(V}ba2%HD&y4wXog|~U2xR_d4ysE%0JZs1h~HgR}a+zqlgg!utwAYNo>^t"
  b"JUP_?ibT`_j+J5qAvx6neniv(q{Za{q(;;M?#AT-TU28MM99?vB~)VrcUIN`=ho2yomkcZ7=9W7A~qWYCtlV8XQ<QxE=AP=AXH-mR#amHTclwF"
  b"a*JXEM4e#+4xM2GRdwY7OitDTJa^Rr(M8n(?}=dp+-TqdC8S{k9e!a0frerOk%VFcN`_(sWqe@+OO{~*AF1I1fiKkoGOFPL!hT@`aaPs==Y3%V"
  b"9CGCWl~vXO;LU3Ru6khu4_DR!`-@=$IuF$W5oX{4xmVT!ZCTa<suRxvZdTR-)u-VBo>tZYxL4Kzv(MB4l2z6LUA@x*M$6LyMa$CxQ8U*82{P9K"
  b"a86nS_)5|NQCMUHy(VM>9QxG(8(3rmcPnHAhbCkL?s(M!&h6C!DXrB3VMJL2;D2HRV18l)qKje!MTueqULV&1Q&Z9bs|Vr%<o(qFAKK9YomSNW"
  b"=XlitMkdt(AB5on7XH)$@EO$szUNs3MqXqC5nf~iC>qrPG3bl}<>}G^v?9>~8jfQF_j_Rj$#_`<7*t~e#dui*Ls!-TnB-XlgWy>MuT<6nU5eKM"
  b"YRc0A!&KG*na1M*m>|soks!?hI!;;xaaGa*vz&PWspB32z4_Y!0C?E|;<(uWPLdG;G9J?bdYO3vK_edloBi7W=1|!HskPYv&3)Mb>2TQq{)Z6("
  b"M=sU@f3X$;FKpQWnoH6FWQNZHqD#^Ng-6l>35U-CV)fMlwP4o)R!&+2pyycw+F#cJ8!2Q1QchX}04dS|(V}z%cGJ-Tx2DwrnWA(9UO&<SPgG+A"
  b"PT*MsspnY(4kFJ1R7KJOD6Q22QI2B+rYzC{LRZxRI4sfuR2|O&<{ZxfNGH+(J>ppd`FPa<gC5rb-bc>?lc3W9AamCN`5n&z=GM^x&=t=CQbp1M"
  b"9oo?WRoc-3YvASqjQ8OI6A*L*ZHr<9>V{$ikSEmvzYEd<39HTldWPWvHGj?lzK+oW#RJm;?*PvMR!7nSmNL-+x-roKUoz1FgE7$ojYrY}i04@Y"
  b"jZ4x27W~cupCH!(5J%DhnfuNG(nZw)jr-04S|rW^XXuOqb4Stve>BelFPzQ+OFz;9<ZRRdWf{%^w))Nibw<?z67<pmg7t|4pajtY{qxcR^z+gI"
  b"=IPP_K`ze$a8}j<30hbKl~~pRu3A_Fo>|rbCQsG@w%N}Cp;^`eS=Y}2E$Gq#<L1%<A=l3V*VWGfJRZ#fH6G0Y4i?P;JWb63-7eJuY+TF%l3vUK"
  b"K7z~v&oa#cA4$&vgcQvIBHYUXVZX}(zWUAq6kE#yTMEnp?pVtKo8is@QRLDAN7K&%L{iHEX<W<!5nIav`cTUOk6z3HP#4Vs>{!bIPZ!MrP8ZDq"
  b"HS5a(WfIB(RNG?%B@WO5BIDHoNe$2e4d}@MYk}4QpI6cWy7kBbuk+6VRIk+m1RB)=*z(T-h2+QqvGdOXtLDf7>{;0W4`tQ?7Qo;ECGW`rs?u))"
  b"f&+*G)X3BU1zgqv3g*ZG;>pMX^4rJ(Wbx7gVDZucT!7XAbKS@R4y(xl`#RA9sldnqL|N7W9#_@@6WPxJK3UcQg-3@1GFjFE7+2N-6Ia#&&Pay>"
  b"3|H0xluy<HlTX$GNlw-Q&vR1)nR8PE_=wK|?}*O<fIrp&4gb{vB~DrcvV`IRYK~(AXjEeZje_C<AWm8XG>&5fGE`#&ri9`FjDq3;PzuBWTzO*y"
  b"CV686WkcctM-9*c^+eJE1q50H&jVTmN_k@gpWs;owB%U>VngBqb3@_*gFey$zCYptJ4E6Eyoh20SmId&q36i~Y2aA{vgOGE1xv{R4+Y8rCoI+h"
  b"94yuWB|6Um5<1TTK~UKMj)LL=924RJN@BwS6nSF<QbOVZMashg4OL?UNw3ubmpIP>y%Np=kvPu*)&a@^!td1qkAmU>R&>JwfKO8cWJBTsVMTKS"
  b"_I1nwN>5V*weHmcAxX~x<m1Qz6iCAXCw9yMBX-OID4oLro)_W)YeB;SE;z#h98|*rCN<9if;7(ofi%wnoKM*Rz^2s!lZ@5@t^?BnmFm?2`5Dy#"
  b"xV38nP!z)fC+k@QOX^tz98OvTjt5Z#a<an#Z<WIV%_q+Rv?1aFKW)PS*dXEof=I&wGa%vtXjsDmz&FDI@rcg>$+8v!uP)C4@QBX=c^l#ZQ}e?C"
  b"v`EhZ3mf7AbUxAnvm(|3Hj={uwJy&A*e%Zi*DcQhqwduKmkiPYStZf|-NnuUM={R<3FFlPhVfYgcrMQY%qPzQE3MT58tYjD@U_$d`gP?2J{Hdb"
  b"%OK(bCLrPgM0e!@QUJpNxg6pFIqF#h#vtMWcK^ZwAt2%blN#ay9U$TX+%wMs)n3*Cv>9UqjDBGQei>r}vmD|9vJ>I~Zs%D8YUf!4D<Dt<`&45C"
  b"_Z{K^^&e0J#Z+Shu^i$7c@W|O@Zwnmn<3%>>$TJY%-PfdbLUwDuNh+l=i*rd1OZS3ga1zhh*x6+Vr}ICiQriS*xOkHIZjvuO#e><qY2ajD;3WH"
  b"rq|Q~c^P8^nj7K)&HzvYuoL0|ix=Vn1O86~zaZiPhgV|*>9W)Tp5$2rSlU?w-cDEpQ{Y(xmHkfxSX|TruNmS2zi;IM-)Q9lU>o8A?;7F(t{LJ1"
  b";1=Qmz6jz0y$Ip~#rn<xSW3bH>9NTHr4CU83wdJ$KzU;W#IMN#e<jfYWtYJLYu@1jXA<H8Vv)fCEl^nl-u_Pm_TbI|PYTQdDNtDhUj0u4+*F7H"
  b"R)k^$i`wA<3f$oVQrh7GOMuk@9|yt#00GYdX~)R{j>gFW@Bq&NSO3ES53S(=M4`a}XrRFXi<!s)F`&T#Zw^rd`}@uT`uolS4*bpmIz-|DmrB(E"
  b"i!apy+(^O!kV@47AW6>wV?*Kr(EH8-!~4zwb}Q8ZUPsjdD&oiiS4Y(WB>T<*=0s)!827>f%kRPg?fT9E?E20D>F41AlR{1de)rA+PIJKlwy|Xb"
  b"wuaRK#@*oo+~?r|*XQ8@0IlHx)92v<Tdd&$(C6U+b&|mWG&D>D4l+ywxjW1O(M?$cW*FiDxlYyrX)#O#w^E1#{;c5vS*+m!Jmuj51x3ICG#5+*"
  b"E|<XpelOJlX)DzMZf3s$%BQLWXdTr7D%;Tkq@}6@1)a_T6EMF4bpX`?n*!AV-7miZQ`*r112Vq>ZZE$9gyOydUE00@1Twz?b^z4@-Y>rar}xwW"
  b"a{$!=nF7@T5S+dN;g7)quamw3Ws<%D_EF{mvz4a<Jfo)rbkc7EVT8Z|yGz3Xas|Kx#&(ebs0F|S-Yw<<i<^uB=_2L<L?Y$^>rv(b=TYVXsj0yM"
  b"p?;77Ii|q@jCzm(2N~u8^eN^66sN%fQXS?2+)q#gHd(*{4RE{xEF0zlwoOn2za!=Wwj<^N4V9+@-Uo974WYpS*Equg43(z?+9Kuw!jq>1IR|qC"
  b"nMc3@WGGAnjGw^)!;_~2GzW776CmaRs}pkr4<P0N3?SwKrxSAnVI9>0h)KW!XP2h~)dzC}M;+z?H8HjWij2YmuTH=LS}4B(7$D{WEtJ6lq%e>H"
  b"p9gaTuN~$AtR3b79_Ne#BB|j4Asgla8#luNPmsX@QeVgce=@cMI)cIhdmZKhcpc^e?l8y!?o`$Rc1yqkoR`4?_!#B^@)+g;qZ4xj&j)h@n+J0P"
  b"2PRAd_6BnUVkJxif>X!=rvh^WlWxcX3j^i>G9u;yq7!oiWnjnwiP??;(g$+`YAw$J<k*e@EeCT0ng??OcL3%AQ@@S@-zcU7l_#bHasqP$*{;6<"
  b"Se%Rk9nj?gwNS_bR7l7H3P;ERSIO!DdN{ZNyrAj<nI*OXhH2^n&}!-d&T8rbglXylle4M;ZLz8W8?JT(jI?$GgtT@8C`;)9XTPWcpg-vW&@<@)"
  b"dqC*{sxj#Sb3o|<xCE#Hrzz<HZUd+Rb#0&lPivq7Z>x0!XRCDsC8~7;9jbK$(_fzfSgUmd52|$o4yttnS*vveR;zUb461bl9b3x*_gKpThY#oh"
  b"gY=yN`|z9r*`1sLQP}4Jo7v|9C|8^T-c_6dnc3$7C0CpQ+f|$aT$GmqHj<YC6RvgxGMjV*dOPO<tD$rQqoH&IJUHh8MnabXXCapXm_O+Ovf1YW"
  b"w=CxY=OE_+U)YubrYz?Hnl0x6XxQfgk}c-}!5-%UIo6f|eJ$q!mxq=C+aTuw+#u%x#un!RO@@{MQ3-Sd8PUK22MBZn>#flNWrM>3y*85p9Nggn"
  b"F6oj1LJ4#Olj!CF`3H0Z_y=?YPr2p+LkV;PRpsFUK?!sNKnZjM_6KwW2Qt3_;V-`d&r#+9$5G}1z)|J_kam#)UmfNFu~Fs$IUD8yFfHZ*=WV<J"
  b"wNd5)FD>Q)SuExOvm)jJ9U|rd6(Z&V;T7fq*%jsiASvbn-5=%w*&pTs@J^5cF&pLqR~_a7CLZPi(}mjsY#ZhQ_bKK9;veP#P#xw0DjVhjmlWm!"
  b"VFhyoTpi{Cj}+zsWgF%Jg&O7oN*(3_yW7YCE$eavCF^nnMIGh=7X)(yHXG&v!5!uSDI4Yizv^-Wx9V~OuNme69vkKXr5xq~$uE!rffVKefE4Bd"
  b"2{XI_e-!2c5Lv?kxhT8=$s6VYG!y0lx-5+X373olhTr7@e&6K*FaG5L*;J?jxYw2eF8<{KBL3w89{%M4#OCDz!{+4yw&vvlvgYLh>WJk5X@}(j"
  b"m)+$7kKN?~Rt0kdSS;oNP2A-HMcm~93<PrnH529mU=6?l8~DEg{q^Mm@y6u=ej4Th^2X%>@5bc;e%<8({+5gaNB89cG~DF@Tbtzpb?|ZnTASqo"
  b"^Xqa0u)>W2wjJgHS{vp8M+I{OfZgQ*fC6&^{R49Y{`KVnExwHbH{9g`j0ST9iw1K8FqY*3LIraJbMSHlg6nbv_XBeSmx|>9a`18k@9S~{rs{G7"
  b"6YFvV{Kta<*2RMXQfuS^3wVP8(PiWTz+~hBPGRH$VqfF|9G!0iG-2cc*-_*Hz)|D@v{K{&rBdVpfB4}6xg&xB3!HBQ>1lxhC@$my!)Jj30xaYK"
  b"xG>}a^?};~H7w)-cb%vK#u<SDzBB0oBrfCum@(-A4kY9O{VU`Fv;N}&)u!VC-+_4nKVjqnxqo>9@Ok3_&CcTisp5D6R(^N^p{L^kFno9cwQ=eJ"
  b"Tl{wc!p`FXzoz2>!Or6W<$2=)<ay%(p8n$jl&9kXsc_=~q+ZMcUvJ|9wcd9Deq77}=LzEhL9%rLI8t>1h$OZF_&(wRP#fX_@IK-J=|18C#Herq"
  b"COYB)(?8+?DjDJd#6RKzo~CdC6MW$TdKlsXU47vJYkP13#-`%|Q(xo(=QZL1;5Fg_v1H@{t}@~Q+6Q+5r!wLJm@?u4&oyuXwld-Y-GO-l$n0+c"
  b"BrD<p5GUdR>@wm3w|{v7qUvt}>nGv?Nh;z2E_t>CczU)2-yPxsq9)`4&K%+a&>i9d!5!iOE~;+<AQ|ETMjPS*DynY*XSIR>$rIuMO&Q_=J{jTx"
  b"BopERrkrm9MH}J)9~t5SrJQd86%*nCOdH|>0i16EH}A^>R2kv{!KiQna1!DH|C?_CG8^In2@>J~I~(EwOB><=-525kJR9NxCK=)ZH4)+gx0-JO"
  b"?d{70up8n5o2GC9CK2KRwVH1M3>o49L8ov578&9JBpKoXG=6yj8>Mgo6&d0IK@H*oq=Ih&v6pWFsOoY9%2DJ2<t2gv64c@WKvir3K(0&!A;#eW"
  b"702NLzaxSH$kO5g8dGcm&E4SvW31r;IaO={@7m%4OWooDM$>BnMbm2mMAK^lN|E3JYOLV_Z%k|f0^{KUrI6qO^WxzFm{e>50psBTb*1A0+}+^;"
  b"u!Z0OB};4pzO&&07$brK3x(hTue0F+a#CyoytCl}Q-k0EWY}#1sq^Cj`apRB(t+Rs*umiegR0>H-#+32bgJP2=(cMCIjP|RptWlOd#d39n5J+6"
  b"1bpEEv6^oI1AO5DHl%9-5Ta`VYO3J@KGSOf;<jr6Mw4j)zZc;FAdzVSnHAvybsXUVm=)mxz8B#E%oX7Qy%*sDmlfdwBSUEcq?~U7?+)PsDDTSy"
  b"M=Rz5yBFaB*C*xy&KKeVr48W$-tEf+lojCtvGQjDL6P7A<tO3+oRHuFFPF#xza`=ULMq|`r-k4F0)^lKi2&vSN`v45-Y4P#$${Vj@7Le~Rn}(#"
  b"j>*CSrPkm9Xve|<E2?h+Kat=8rG?-DqMUC58P{e3o*Uu;LK)%#q=n!CK9S%79}(gKyl>zE`w`*+EUIq-meOVcY#ZVM4&31ZgKXddB^u%Z4IJVD"
  b"3lri23>@MC_z~g(9U9^RDXMP)MuXr1#DU-e9vb2SYp&Y?;e*=&1%2BAK7iW+X*1UWGgcn~7b|1~VKdhOGFBe}Rj%6s4OAZi@hD^iJT%t<3{)Qh"
  b"DKyss9Tv?2XBW)@)GgNm*M!#r!7tYVm;U1cQ7P8}RDjn3V=C7HLx9%-Fk$2Y!2RO^Kq=P&LV(u+yr$y;JtNlv7$nyLLQ`Y|9aLlkn+?|iDpO<w"
  b"0aRoI|5IcGw@zdOo@Cbnl22p<eNSWqT*%e|rcPu7d{1Npk{Q<lZ5r1B$`IE9jno|h&1csE<051OvM<*GlVsNc_OTrS3@c;<8B6H_k!05akPX)X"
  b"<|t$X7m*zS3oB#;@s1q<<tStWUiQ`jr-s)7rZ3k4Oe)s_J4@FAq%YS2h(jF#+>q7*l47a>9@}FBT3OZs>wMM$G*{LE)qU0heSy{iQG(V1c7fIb"
  b"!hO~O0D08`^L*9;+jG_dz;M<9`gVf>&VAMa134Q3@oUxrBp4e3DP`6HSy|QrdAz>^1ZLI&GgsCDQ@Xzc%Gz-P@Z50%QZv^9+FRBEe~cOd4FuEy"
  b">08zTURTxuRv?!F`+gb$CQ;S_NLkhaB3IS{A5qo;E><4_$r)n<PFdCgRel-)M_JYZOj*_eTTa#iMOoGXRaw>nnoiaMMp@PYH(AyJ2vi>dlNn<J"
  b"C|A}23w;^^Ay?J`u2dfZmWdkyAXnA_navsj5m(j$E?3q8CRf%0aEBWKA6M1^5Lea#C{NY_s5Qs|f-}egqdV3C>3r4!6)n~QAUD<l5iZsN(<;^h"
  b"5h~UJ2`bhB{3+G}rDWs*D<;+feI(Wa9xm1aF(B3fR4&#5R14Mtg(B7guL{-yj3U+n3m(=1ZX(tJ=^@quOdr+(WeL^+QXkd<dm+{VG#}Oh>RlKC"
  b"ObgZlVm257`5NK@C?2T+U5wTNM1s}<z<t&Mbnevw{_NEO`0UjIjp)?@Wa`xcU+UEXTk6#TM;sRcKPlG%OJC#xX!{lc!}=Bh3gp!R=F`;y;@;H("
  b"r|Q)K=i=1??c&t|Wzy9F=Hk@>^y1Y4nBCO@*5cIxaq86puHV%GcHz|lwBOYMKhV_yt>4uFy5H3S2;tQMoZr;}-P6?p5Yg2E0n^n1+tAekJz^FC"
  b"Thi45HPF=ox?L6l$QR-PV7t`;g}W62JG|8aU%3?lNV3%d6^9i89<S8_7_Zd<6R*_)kVq8)s4V9JT-cTYhojX2f1}j_eWTR@e=X+$HrAE_Vx-jp"
  b"RHW4bU;PvTT>TUQh5r-*g8vi&N1D|E#Ff<nXBcAxw3pQZvX|8Xj+NB`jg{2_Jk??Y7uI3}E!AQJ1lD2$0@h*!;e6EroJ!RJc&iZs(S~9J)qr9H"
  b"D1c%E%%l+k3w+f9SxMCar-Why{Cm{__IuR<-hN^Of};@upi0#Ni%Qi2fTIxs%A^qi$D|PfkTQY+&3M%TV@K5i#(32MTu0Rb)Ogha{)l1&S%_i-"
  b"W3SZ#%XrlRQHWv#zIfFE!+6yJxOmk8YDd)pyM_?~*oI;QVn@{h@psh$(1v0IRY%nUGlpUVEw9x9VMo;gD~4hNR7ceTO-I!MNk`QIwuTV_+=vkY"
  b";w6Fs#+TIr0ca5cBgWwYnnKk9m_pS7yd#1Epq14DghSN<+hq{}`o`e_aYNMs{$~*ZFkcY?=3Nm1u|m}W&!*J@VK~(R^oU{uj6>A{s;AWf6gD0K"
  b"p8XO5&W2(GwGq_;N;uU4oe|XmXb&C%95>bh8+6qHmZQ}H_H@+&airA&Fvt}F3P05Wd=AwC2>jInZ4T7|Pd?QFWe(K=V-D2;erFy5*8md%ayk(K"
  b"A4d@Znmg42`iNo!gFDp$GjY`cbv)GpO&AdY)P`aMZ9LTh=VjIbT0GSONEi_TZW<8*JbYpU=!jwi!iHi4?PJveJ%3^YgEG|tzlmZ4yoq81<%nVf"
  b"OcB-r?_<>g<A`DdYG2g>VuxY_;D}-a+0fMi65bF2+=yZW>n7C!ZQT$7*@$8TGhfvKzlLH1a}(A9g)-Fvy@p}~CNR|j7=~g4JcVKd{?gR}xQ1c_"
  b"joRS>6fe~Q9n%m2vxZ^=xG&WKwlCEISYg!xk}cH%%zk16f9%u&v@qfUqvg~A-00K++9B2f3E<QLV%*dLndH?0V2WV_&)L)g0@2g~GJIhJsn^s2"
  b"bkh$3=z3uTrP0&@w$Ic7WV;Um*kWM=wanB3m>7@&j$vT~p2*Yz$u!~t!ok!5`^3}%`oz=$!NJr4YU<Sipz75DXW`WWW<1pa$LG`maJtk1#F$|N"
  b"Z?x0_QQOo3x)hKBF??YIxi8fLk#X4oMFS53=XzlSG+)&L>ax@UZM4(@N3zrbu>cPN`KQzY33p)wk(ty1?3mO6#+K9p2PM`450caYHI&o=UW#D@"
  b"nB>&~dVOI7G?df<4wBRXGnCW;KUEF^FnnPH!h2x@GL+N-1tr!24U*IW43g9V3zF0U1|`-30btYtl6lkt2PfhIKPut@p5@d5se{x3*yz*&_A}H0"
  b"@G8^++hEiIk9pJql^)gsj(OAp@Ez6x{$JDq{9n`oU?J84%@NcAHNC$BYxCs+r`Oa0`c~8dxDC_+Cf?Nn`g7C)5en1++6mMFRlL6gW>nMx@_k|h"
  b"JB4Bc)pXPW)O6GV&e_xfTZ&-=9s<+>*mu+ct!&f*87#m7!T-|%FS@@2jC0fheJ>FKz<Xf>*}A_2GhNgHUg6aNFMMGG!Fyo?G_=11(tKe9`*zd;"
  b"lOEOq`gYU-*t)+14O`R!vbetk2YO)x9N%37_upLu+236Q0^eN&jJ?wVPrcIthP~4Pf4$QIUk%U!yaM0=R}IhsMh(ybmH^-YG7iuID-O^Bv;yD&"
  b"df?9iC-2e$hGX9V^779CPz}%lx&q(;PS;oi+49c;lmOrW?&;D28`;kRF#p~F3jN*yEdSmBdEn0hChyV#iKpHGIep#$IDOs#H+|j!B=6DzBH7OY"
  b"V)otuBk$4y8}HHq6z|dji~imK2=CGXci_(f_36?981>!&cHqweZs5-W?f>5ZXW-8PW&GX%THwzC)n4=fvj@-t?vdXBknYa`P&3y72rFa*GuO`n"
  b"EZ5Hgjqh^;JJ-(v1ymma;wWSTl3(5ckzd{bXYF$W1{Tc$1s2T#1QyK!DNf!1yG`BzBG=CWF@4?u)nMKL^@q;^$e7XrAbOwyNDa^d9}ds~8#d1Y"
  b"4GmfY<PBN_p$J+7nFv|~d<j|u?ncr9bO~AmiU?W*VF_9TUI|(QUkO?RhX`5&5<<@b?LyB1R4Ug2087#VJayRsN;%H~<Vw;36?54D$>Lc97&^}Z"
  b"&D>c75^dQ4#oSo~DBM{CYHZm62RP3G8cNau6H3wn-r89MJ2}q*AZytGMmf&``q^0nKRM3<9&6bEXl&U48aB@X?MBi8We?y0<VMl~5jM{O%H>%D"
  b"-A2*@3O3IH>qgQ6_T*Uu<3`c}eo)x})<)6+>PFH5QRG<zN#t1r)ke|*b>mqB;YQK{+D6g=&qmS#7&gxV5Ju7g(BfGGSx(si$l_T812)eA7dFoU"
  b"E8<xLBjQ;D0yfV9{WZ@44K~jKN8wom1~$(D`!&x2`bE+KUop=CpfA|~_2gLt<IuJP+w#u=Ix^1zdM()i&*E7Fz0S4+vh&XYb}iWeoG;k`axK{a"
  b"Lm|%rS2524O@Y?|<{r-hGBVErgs<}ea30SAU^>zP@U7VZN*vDtnGe|jX9d>*7BbQS$}Z0VNueGAlP%H#?=8;(ur1F4N-Ea@R4vj0lP=Ezx2o9y"
  b"dN0xeW<Sya*MWHf>f~7i7c1fc1}EYHF)Ggi8!OKN>fhJ^#Nt^4Kq}$^1}o12=HJ)=b3W1mFDlOgG}u`Ky5d;_5!_h=$J$u~+vHgTfi2PjHso0Y"
  b"fGyGi*yLFQS_#$xu%*}lnHA3g3#HfqNiEU=SL0a&)E>_P(jLzNG~rnTvf^0-qYBmmcIMIn!X3{6yPDVlWFF4}v)ow&GTT`L>fhf0fw<QIydBN~"
  b"RuI|%qpVp2C{ttu4WwBEUfR(CES$~(jSbfU`l49_T)fu+_NvzaKB?CL=C9WP;(6l%#-LdP7l2{|Jcwcg{i9g}v!z)B>Y`Z#X{1>LfUe&F+-=qX"
  b"JNwQ7k1o*xGyBc~WI!GPUwv5vEOc1|1pCebhzME(rA}l6vJBDzhY8F9fC<b2cnQn_;&NF7@O0Jy*9+1Cw{g}0<6qVQXJ^&`c(2z0;k?rUz|P|V"
  b"7lvX36LeVv$#Pi(+jCh1esNg?W690|4o6u7RLRZ(O3BUvKFZDk#6?*Hn9Sw@^#^nVFUrmVUr5yeg-X=`w?WkaO}XX)lIZ3E8betF_eNO*Cil?+"
  b"u0>e`CHK(**tX6A_(oX+*0#<8ovqFR^hQ|&Q>@Mbszq4?@JG@C1WeKa9XHPbF+0xzU0~4xicih~Sy9;l0Y=gR)zG#B2~N%d$b{1XT42!uo4?cn"
  b"ug<mu++NWEqJq-^9y-qfhEL7`3&Yd_=10;2h)>P|_Dj+M&Vtkd!Whm07B|lUD?85tTVT-vt~k;Gmx9y*Bs<Rm6F1KR@+;8+xF*g4!R&7VlPAsr"
  b"Xok`NPchK}b~ji9a}f^#)gI3Q>*84hf-TYkjULVcN99=qS5esjgD%klf-cbkR;ttiupQ0;RZiIet{u(+3T@c{m@`-dYqZn>g)&$J6LZ-B@;A=`"
  b"5Odi8#?ZC{Uocn$!qBz@ic8V}E_`7F@h?~dOUcdwsu9is#X(pD!W+&3^hMGDMzYia1w_&SU_;UXs7_b|{7BLP%uQGW7DCbh?<`mYpw6}f{?OC`"
  b"-$Bv<x20JFcpA<DoX)lbIziF^^hnYHN-S6d(;3bI<V4Z|HFenlG<Dek^+?hIz!=T}wkcQx4ntT2+B44qd^XYm#6egC<wVi}DB<7%YLv|Z#goke"
  b"0z1+H+B?z#13S_I@`TL+tU%QPl=$EQbob2x+{MlT%pukR+L_P+&-Tp$5jxKSUE$RMHJQ)>KWx+ipDoV;KrYV#b}r8WXf4kHKQ7M!eV5Py`RC98"
  b"$qdl}$PCc|ROHP8({9uOQ{>G7Q9sfFaz4@lNk7s73qx1~Q_9c)<KNf-!9iF9gNoJx;g8k<;tk3HjN{4x;0sX$y$;F&X5q>Jx(QJO*#yb~paIGO"
  b"+K<)&e2Ufq3e@5OT4>e*F3}YPz|!IYHEGrX2+tJ+_2kI_gNzyhNexf~n;IMeY}d&E`hFS#!2eGJY2nEMH0sF#&5zar6HwLxHR{O$a*Eag-&NKD"
  b"AK=LW%#YRql1|nE4(Q1NbBfjhtb)k_@Uh7OB$del8H*bM|CPxB^N1S(3=YNs?0nV%OM=z`Y=PDR!F|>Nu<^wJ85_v~f%3=!9M2j7T=U2Q_RJaq"
  b"4D84Ouja@BiR8!ux-O6bHk8x>;oZmq%yQNN3{chq8WiRMt>(x9yKdG2*j3g65R%jZm)yt!%W~EMi%!-7nG)s!hUCZryl&P3J8ISecrC&J6J^!`"
  b"GhoO8j$g<D%M8&0OlZ~tnN-LD^i#+IR^-hAIcL@ZNodvqJW|L35oOi^=w;RcyHLmh;ikv|r$*EPm!-%7(htG_fke~+`18^Mi(kkA@l(hFfs7gf"
  b"+ttqjFX++%iC@S8x7p7D6;aj!12xD264}oIevBFc^L`oui$%x*flk%|15nlhC|K43qWIMT6*<-c_CFT^>jD`8b&A#j)Q{EyS<b})P1(f(sMy5;"
  b"6XMkYhTO#g;oHRlVk6c8BUn)b{#a21Ov=Lnw)?{YX@}JToA}iMovjf8-@c{*?f%07xCv1McdHQrstnQrHp<Qc=>Sm!4ms8VwEM#WO3K3lyonJ3"
  b"v-`sV&kNE4BATWEw+T@LNXo+jvirjUTglD=HV9Dz#reYl-geaiX?vys+zU|yLwTkEwh2)KbhX0)7qi0wwFyxJ!1uxd{A|?$l$65(l=#&F-sZyr"
  b"2szdPTjIk39^k?O0zcIOTam*7-9Oa<O60=<dA`E|6N?)GRKLRkv@50nvk6fHAauh4oovGa?l`3YWNE_z!fV3;iD<(C$Tp<_JhK)7+kTJ%iQUx!"
  b"wS15P?nKf7kFC@J?BWjrM-5N|RQ99*=>i!6vRse>w_L*kky^t6j#R?|zW+}H%jl#4wp_yj=~Kf26E2Ve<^mZ3xaXt*axc;W-80VtlHgebM_I!G"
  b"kXpk5+~%YJpHjmC&;3sW$t;io<pLQ2H|C@OLLAQlT;N#)q+7!Qj8ww`o>IdB=u^W1Lh4TgK|GKFol?UA%+90$zvWK@oKM36z)r&fg-gQ$ZY0(L"
  b"-ky*F;YY&(s6@j7T9_CCn`xu~%tONgzi6ZYS2x1}r$oa61xLdH;77v&nP#K_F*U;h6f4gG@<qb|Y$4VGG<%Q%^FJ2>vs{n?s~b=QiZrAEB_^Z*"
  b"RyV@|)lAs{(H`aj`ZvP?)HTBaGzAX<FEzsf_ZOr982?WLzAnQ7M&elm$0?8jqU2cv>nM-`LOhTG;3~rbgdOGqZ@HrYuI9)A+J2A$Nw=c_h~&rt"
  b"w0w{OcpSq4(;LG9tr^1s%O2(d)pnx*_7uYb92dg@Diy;4VE|AA$`$4TOlhM4y#G%F8W+O>r)Z-97ynNK7#G6<`7G7}ss2v`^c2GZ0}aCg^Ay7Y"
  b"_$<}|krL(sHyq{x^yAe5APnXKXe8DFi{Qcm_V>a89}MOJVI<Z8q(s93wFScg-bcd$eg(q;^5fM3kOsp66`jHXaGb&c72xFog5A{tCY!<mB9+1c"
  b"RG1h6H5j4*j#|S3Lk&;^c>KZvpOC@<6yW6n^Y_95`j5f^Z{Ots;r7A-_>95<bSuCC!HmKIP1nK!LJ*<=0Dt8HX)VtIy!XNZ6d=|CHr(X_yZ6EY"
  b"?j6<vUe&?@wOqpiLJd#@=i<Tv1%<)^h~UBjV1&W}W+B!A7K6e8y79sRV6lz?l<&d;sDi=)ae~4DULn>2%&v|B@8Hz|8sNeK7~sMIUm?~3HnSE1"
  b";`zb>f!*Z+^xeV%1LD;I|MleoXoSE44bQ;=TZh#FkW#<_HJ!l$l84m+@kCAof6c=I>i)w4S%=jDM#{qhSclaC??g@m*?H9g?S0h&Z%EYvgG|){"
  b"3(vs;W`w{2yNMA240P22=XBKp<$}Ng%pH;d+I-akM{K<TN=elL%1`D2qC(XHeM8j&ip{|RrW=v~a7)zzA!@w=VuZi}%TMM3TUfvW&w14WWQ4#0"
  b"-+k2q&~4QLo=w033D3a+1Yf`bmul4kbxhR(W=Pcm-(SE1pqjw}k|B`*@XQ(kt8w4~bgK~oVQ}C9{hz@BXbwyR`=7x9Ltl^qS5?3PxP}n{RaL+N"
  b"H-!-aL|>2rCot6kzDv9TYhTp?m`S_=GM&KzjZ(k?-G~tZ$sXnbD)W#4w}ue`(00`UiV92vdYi!kQa8f^cL_`bqv((Tu9(3Ab*m8p{^yVYSTIZj"
  b"w}}w}a;p&mGv$x~Q3p%|cQd>JD@VWqKr_4n^hUq|j^vO4;|5Fv!e-V0hDN{vcbLHed*hG*#w?HlJW1672L?<7j}qnqEj7adD+NpgBp&7g3EhwY"
  b"FHpb%o2?N6WZaMdnk7sF<$Bct$ra`S8rzTn;R8$qici1+9f@KCf^k^`Cn>xE{-ap~@F=_i9Z$dkKH87~JOfMvm#q;2w1yD@;n$D=5iXDc-g?ym"
  b"y8%oCoK3(1r~pg@otnV`*@zJV02)jKoSMM_EJf7;%>PRRn@zw0fX|QsvxX4?wirwUnN7d}C;v+WHXP;w8nDO#$<4n3Y?-?O$C$eT;Ui1~50|?E"
  b"B5l<H!)?_8`EAt!>}=HmhR4VOS})H5P%OX!cSh9#wk*2=0^-#Hqxt0lt1G|(5iGj_O(WI;{`lnq$v@QrJ{`LO@jlf7$UoHqx<1tbkw4V|D+a*<"
  b"{eX`Eggey%c6-4AF)>U7b$h`9UU1a`FB!lAmnBRCEg8T8Vm;CUTX59@GI7-b#`Wa^f;-g#Sv=JNULs5bwcX_b^bf!RS7VO=MHmqQjy4+vy1ESn"
  b"aJdZxiT@M<WBn8Xam^J3$N3Qi0B8{b+GP;|+F;%Q>EGA@kYC;athv7fa0I{uw79<my~ef!#FM834wa_^|B$u=iAvP~V@TBiVFbVfA<eb}$dI-J"
  b"aT*Z;=eBDBI-7I@{swac>%oozaO!dc*HmKz=6+%WZY$LRFo0qMavBi<JbYmTR(oLs@_Jzd33_1z*4kMEAlz94wdGj@Oxsxlc`exhpD)<}5#rbY"
  b"a7$PN8beqE&_P%O8~;xO(fv;YVj@ff0vb#MK~-!48&hln+fj%D)7o(Y`P^{=h0k&Vi3f86uhMb?-C*7TGymQI4gKB#-RpA#cF%GG>9%VD?7@x!"
  b"qQH&;4kG3O?;z&^J`?5vJv@*B$sXqch!o}l%Pf!qwJwkW6)ungwl0tXzbxkgaNp$tGSKA#%N6DUSexYmVTa`b`X}N6$?R_dC#r7&A1C4gqv~$~"
  b"cM{?OpPX+2r1#+gmWJU0(%RtxjN0J=I>zAvI)vc?nvmcD0EOTI{AJbw9nTs8A!XJ9_skjr^nMxv3LMq}4K3CIA|=)V?;X|wf9}-*h3M4*ujJJM"
  b"+SAnmfZf#rcB>HqK^oNo^=#Dv|6|nwV`0?+d|%Z8Jzv!U%5BvFoUIW7L><)uVR_X7l`_=<I55=#^gh)A(%IAjtk={56}8j>@3PbZ?6uSZXR*`)"
  b"n|ag$7<JSE*mTqZ)^yYX3SiU$tzFasHeJ*KG+opI`{vRC6m!`Ci!IUt;XBd+j@r=y0V>e}RZ-ahWaZKU@zu`(S5Dag-X6~Z5UtSxR2$9#R8iRg"
  b"s9DwlOjp(c@KeYEx=_dgxlqUfmQ=_Ab5Pa+Fkr|5DNoh`I#S31CD+dZIa0_0wou3cxm?2mlUl<8)HuTd(>TKc9v8y_9T&p^_!Pqd_Y}hcdi=rx"
  b"_xHj9^!LI6zxTocz4yWa>EglxjNrlniQvKk9pJ(N8{onLub9CBdziridV9eEd3(VDFi^k&#ZSNi!cV{fGa0}EG8w=DqN?Em0U722#~bDWTrtQ2"
  b"RUPI5FB|3okP_wrN!{fEE}x772%U@qPaEO^DH-Ac#vI}S!4u*EvlHS0L>uA(9vR{R=;Gl4q_g1xq^jWoqpINnI$72M6<5{)lvUONOHS4S6D8IG"
  b"eInKYLm$=wpybs7<>J)=tKZcDl}gnC|9jN|1ANs1%6QcQ{fJ@%*M?#P`##kHPY=}ry*||ebPm-4nLpJ5BJa`xbl}ec-%lF^mQEW4B1+N$PC3s3"
  b">o?B<+(yy?;zrT|2{z9G4>r#M+cVDr?c`Yl)X=sA$KqK7uFkdt-{e^X+b7Qf!Y<DN=Pl0x*)7ijYc0<Kgf7nkxZ+s@PixEpM=s9+^5j_qA<-2C"
  b"%;H%C`_2^v{Myk0AllIZZQ9WRSK845)H}=pGuzPtM%>W>{QAxTY6{E&j|t2H-Tcl0B_8Gh*%{^muT(b#_*^ywnSCDwk9{8mmc|tX6Mq#1U4Rt?"
  b"o;eZ(csCLR4lfb}N0`q8@UP7SBrU=N)FQ$IYuCX8>{q}8153aI1~k9}P!hlcOD4br2E(`m*3h;Cu+Fvvq}y-<0-bLIAs=r8_2**)4BKM^@Q7jq"
  b"%7$VCBe_}wK<!xr=;T=g!s1y2c4AorX9$e~qm+ySAWe({YEFy-zFLU_yda4J8Rm!r=v{~cGwFZ=D6@Y85gmO3qU?JDU)p;D>i2U30_Af8nn-g3"
  b"QbltDr$BQ8fU|M}IIwa8jjM73J)v>}uO;RI!WiZOwHoFDu^Q$9#}eiNCB)?c|9<5GP*vjr_WaWUFL}%X@pa4r=XJ~h>}JdX<>t}>7E#s#uW{-D"
  b"nu@dma)q=3eQcir`e&a3%Ho~@df?{)-&mXh2hHXIXG4<#<UW%Dw7HT2R(g;DMSPF}i6iC#2Ud^)xy_CN6wQtS9lwqNKa1r7*_P!2nu_HCG?wK7"
  b"3&M>7!N83H;)vw|w`Jr3AuEFc#PNawAMt_#ULk@3O(TK<eVlm#M45R3ZG?FN>VJ6w>}_=ceh_m3e1zfwitBO#RI6|S(WY<#)ivS)3080ckRaj#"
  b"=O5w$@xyNc+PrT8Lz-^^Se|bIdYW$mr?cS!8MJEwDi=cm?x{fm5THQ;s!<;SnNuGD{wf~<I1V2H@G92<QRf~3-?|(DP^26I;E>h<M|&IrxMUmw"
  b"C4SZc-*eUhmC70cgv=TN@m<yd>s{6X&s)|3KUvlR6j#;(n0y)mt$-Q<2!I*^&wLsIA$J)8bUD@mqC3_BA2-$k3_KYD3@+9I<}20#QYqE}PAS#_"
  b"aP}AhjOiEw{hJs8braSBPZ8DuyiXVb#Dy0D3;fjqi1*b2xNR2!jPKO}o$b{DnC;a82Pzi<q8k?hC<zw<$gdUw+|bnl0@Kw2PGA-R`Lz)N6{!&c"
  b"x=PgnOiI-O5u*_Sg_RKj7?KeI!AI2ryhqgmg-6u^M}`prqJ<Fw-b2*^d1Da)4Q3Gm0UZ$mei#t}BK8mgHDA>MapMpHTHFu;tNPvmn*81XU*OLH"
  b"sBGQ<18m*^l!?y)W&PU#hxyw8xR}xb<%iD!S>@XRthm_#bG6w3mwnj)ggVaw%6HiSaXHTcXgSXT13AwD`Z&)4uWH!<wprN#YBtXSGd9lwicZ-8"
  b"Kuy^IE;88w7c1ESt1a08h~3x#ci-3mtu@jC+9b~b&@|Ek{Ugr-n!DHl1v1hBG9k|agDuhl)*jCRd#Km|_@meW;hfk2uC><y8nf2`kjl;h7fsaw"
  b"07lgS??=@D%D2=2*H0S+<xd*~n@$@9l};N35H%YF5z!R{>&_Jf<<1oZ|IQTzCD9cG7SR<16M_{4V?`1Ki8&GkmN^mxa5oYJp)L{xe)tgt?%@#x"
  b"?}QNq<&(|>ae>SO(lyKjB=5@u+U?5&<o&+`IJ&<BP_n-RS-igkpWL<srOvhk*~PX4wvV<0Cmgl|i3W26RRwbc3j}im?*nrKwvA&0sEuO-uTx_K"
  b")`(&QwT5B?u!dp-$%bMB?}%ap)8ttL&g5AG&E#1Ft>Re&s^VD#!Qxp1=j2%fiL6-zxh#zW@|=tU44sSuGM|hBBcF@{0tk%)idBdLbybK0Pg95j"
  b"X;X*-k5z~QxlD)xLY;g9;Lm#k2GV;1jPG*-X6<tVQSEaAg70$zapiLY787#<tKo72o858(%#LybLLKG-%NXVXpcCc+8~)`1u;%3fsA%N@DjVVf"
  b"B^%-aQ4rz*uNdM1ofzT)@8aPB;Nsx{-QwW^4`bi~j9%aYnReg-!?V@_9aq)?3s=?wXd>1DmEY9?^Ly0+=X=!wwRqJ5v3S)1fJ)T?gi6%`drH*-"
  b"OGniKM@Q8GP)F4PLPymBFXGezg-X={+|JYiN6*v&PQKIu<wn&3;6~K}K#9}=o{`i62yD~=AVSmue?-&)u{+cO4@A@fle5$TZL!n=8vN4%x%1Nj"
  b"5bx3f0q@cQ{_fHN#YWNr(MHk%a?{ZP$kNaODLKyp`8Cf0^)=4{{x#15@HNi?dH2o%nikFh19r>-rESasdsNH;-a5<y;yTO$e2>ckjaJJ6d|1l?"
  b"_%OHu7aq0&oNcrLW522aAzZ2fO&zHL2A8M-uuP}{DJ7@@0tTo7MR}kB(<q+-Z{wZ;0qvauZQ$nthCG}BETESG<r$X&h4+>LkI$9?Y0Z`a2&k3;"
  b";fR(2e;(%nz5kK{S-O$|@wVmxF?EmumLcW=gHDhE@fzj<T`!OUTrZFTBrK2tOcam-BP@^sa1)RL!`Y4j9odcnC994B>cNfywWp2&5T}j-1f}Hx"
  b"mj-hKU!>&$9KekM<GhUlV2b4dC-8#-iEx7f_O5~fwK0ML%Nv3L0epP{hNXD{+<|!k+ktrjF?e|a!*_WB=XQAkN*Z|q#}9b{X#sZu2=#CQl(cXG"
  b"ou+UB!l-Zonx=387@u$f>2q)aomFrF?F(=Lpz3b{#q4hZ8{=;QI2+;t5*gwFH5=jqw3=@L*qLtu*%;yhvzl)KkDG4+HiB;fT7ho?QuJ*B)8TCa"
  b"NMvjQ4`FNplS^y?rygtpB@}D{+Y)R6FSg+U_2S_Hv9sX;9L{S2?Bd}8g2HP7LcePPKC$5eCBth0yUuF?8P00~7S3w{puuYaNWW_V#=vU<#K3C-"
  b"N55+UkDzM-=C*4Av7BoGQLftog=<0qIWR&2T&+O?wV*)(G@n5M+Ib%V0b(Bk2~-~eFIFD`ELI-@vj!glX$2nvtSQ$4>dzhlY0e%2L(ColZlE3k"
  b"Ol=+kct;)qcSjxpK13b?i9a3zIW-;uZ7&`H5G@`7jSe0G<c}Ny*pSu%=Z_o#=8qf!;#C|0<y9O3<W(F2Dij<6UDq1{7>gSL?uZ)!@rWA%?}!@#"
  b"ZGjsB|9~3-6pI@HJ60P3I#wG2@HZO)?>8F(@yr?l^voIo8qXR5^2{0maK#z{7tb02Cd3*6L|4`U8duf<UVIt>)>hU5DtsCNbA1{CD0~_L2z?p>"
  b"Qhpi%^?n)wP<|Q#1$`O;;e8qbVSE|^;(ZzcV0;<@ljRu!OK2GZvQrrW)>0V(j8Pc@>nPR%2;vw4e<IcaMjzGzI3LylvX>YEEpQkC;7%9;w2fl}"
  b";r$l@DEZX^1A7+%+-w&CwrUpvPWROTF&h^FSNawKR{9nJ=;GA@uiw=Hm9G{7rQg*7xUm)ixl>~UlhxG$?$p%*;$jv7sb3ZW{m<0_RmT+pS!fjj"
  b"UT75ot{xQuVf_>VVEq&U5}nlnQmzyM(X12!1`iVf$O{tz69*FkNru${{QnXG+Dz2}qP!6SX1NgoXSopp$xGD%v`W<h_<Pj>@_W?*^?TI;@q5()"
  b">3h`y>Z1_>h)UG~MoQHIf1?orq@oc4p`sB1>!T3?!I%*NvPabcw|Lb7uz1x04Tcc`4M)`h4@cDjT!#?>5{3~0G>8!aScee-)<e|+*<}#{)@2a^"
  b"#7YqX!b%YV>o3&-K}Hb)o=6b^oJbJ?u0Rn1(mxRaFh~&r!Y~m5tt=4%t}GD&{xA^%FeniLR3{Mu!!Qv6Z5j~)M;H+S#SjqzlV{ZdC^ppr8h~O0"
  b"(0*bA5@yu_r!>_8xiZxOckB=WzKLQ3!G>Z3=7?egq}>n!$lMSCe%lZM=+zJbXVee@yM|%|RMQXvc+wC7<j)WR$Su_YsmTxljC%9{4rufM?7;H?"
  b"t-bRAvc2;F`MC1{;<57psjl+?-Kg^bfTr^RV<zALiVolalK|iVk^tZU4*A~zp!nYawF2M(#P{C-58vMa#K7MGrLErpC!5~@CY#>?I}YCf0t?>&"
  b"2mRgvo5<b(n#kS&7{1;B&b;0L7VpvlY2eQR4|v`H2zcHA4e!zcb!^@MZfxEFwrbu0uXx@7u6W)6a%|oJ40zrEZ*1NG3V7ZCEqC4kf=b>16iVIz"
  b"Hfi1f|3%&a{^i>MedOB!G!)tZdk@+G-1^x7%Hr7o$Ku%l#^Tuk`qtS1_08D;6|LC-+^N|B3W3=Gj%(QfG&#=!jBD8dLTcFnC|%hA(NEa`^-kFU"
  b")=$|0`cByZuT9wi)lb;~@+H{-s3h3{H38WG4&vAVKiSv-W7yaL_1D+{8Q0hV-sD*WpQqRWLZ#RMW~A5v9HZC(hMm{|1)SIbV4K(g@|xHH7Mj=q"
  b"N0Hb7A&=Mqo7>R=E3wxA^sv_eovzmaFtOJFF0t1D_^{Ui_psLhnW)zQE2!51^OM&A_LJ8D&x_Xpm#kR>wxwAEn;_Q!_8->(>!Mi${}I;!<DAw2"
  b";+)n1+;G+a32W8>4Qti_3v1Q@7-rT09A?%48fMl2@?+Kj_G8un^kdcluxQo*3~1H>K3~=VnO@caLTJ_iKxozg3ux8=324>;D<{?f;U(4pQV-Su"
  b"%W_!*fpJ*_TF2D@S60;khDy}{U`W*fkw4V{H6zsk3B=R@h{DtW?zYqbk+jqR$0;`i_$@XB$-^lGGPo%O_*5wbBo-(H>?I%svwa@~m3<!sN@O1d"
  b"B$plp$zUD?;7=O_L^T@(qY@SbRPYr9Lhuy?EzuPO2hSA*2G11)EYTGNOUM-j@Xi$k0ml^tF~$`HCB_v50>>2uD8>~8amN(|xPlb~x@8pv#V`^C"
  b"dH4|od-xFq8x0QxKMW59Vx$cOxw;JmZ@CQwgrE%s+LzA*2!+i9b@9ss)bPs#MJB=nhY!L73&X(!|H8oo0mH!q^OC>=x{tsEH-x|gD}=xUEQG)V"
  b"ac#f@@>jqE5j4O9|NXxM@cq97=Ka3|pWD9!UcA2p&bPk<&$qt=#j?KxGrGS6va-JeU$VagM6$mFgR#E@d$GR*XtBQoy}7>wzPY~xN3y>IY_Y!s"
  b"Yq7rrw6ebgX|cZpv$DSf*-^g({ZPLHHsH4d%h0w1{l~Tg*u}O3A;-1@Y>u`A`ct(7B?qqq`~;{20KKOJMSG_MX?mvvj1r~;DpYd=nw4(@f0b_o"
  b"3X*OEi_>ER6QW}SkYZy4g<@j^fns9=?w4W%x0GT7`+Z^q2+Lsu)5>83`OIMhPs3pY1;Swi=JQzt$naSMukcv|uJBm{^VwMgIPF*ia@JS_{9slC"
  b"gB?}_3SCnJiN{a_?@dqxx=m06;7?Ek>_kulZC6eMD#T0!WUWjCO(u;3OeT#2^9PLr@du3pvEYmXPri%-{hW*fK9r0C50#7peU*#?0SJu(qcn^H"
  b"MjMI(MH`9&hV_X8toMlmxa^4nE1-!2(jbWfz#xeNmfna0n%;;4$)Sh>kz|MhcvFZ1o>hnf*-MB5YfFd%s!E6gn@WfRZcB&)w@iovl1hjI+e?T7"
  b"+DnK6?~jK9rH+RJhf0S6hewA3(MX2^N$G$BH|c-^E$M&)pksgn4Ml$fpd5Vyq#S($qa1w#MAv)*lk9r}VCj1T%-wqe(A|3i&fR+g632T2G@W|_"
  b"<9>Srm{)rO>Jxhc5Egp^_zQai>3(|xH#m0!rv`Tdvlny%FcWkFlm2r8S^IMWSo?DVdhK%ppzm`6T<voLZRK+UtmJb7k>qm%Zsl_Vl;m>)-Q{xv"
  b"#5r>U$T@QYPZDziKN52S5D#+#_YQLct_E`g{r_?T77ud*1`l%r9qn=g<=}Dx)ZlUgrrmM^i`{Yp;Mj5k<I!>g)X{PR$kB2F%F%KHs?Kr(o6d3q"
  b"kIr%elg@Gitle?~=BIK3wxn_btfX=RI*)P!@Qrc;C1r8~j7V|<ut#zNQ37%T)9G;n$l7rN?%Z(#MALBs`q6O$l1Op_wnuUT#P4tdWoB;zi)e2G"
  b";a+b7c^Pj4{QYhM6SZps8z5=|$^mKuI|6C~f7)pR(Uxff_n2t{-;QYl&;e=!cc^CqIHhL-KBZ>@VLfI7$RK6{ejjE6d-i1lAKGOCL)m2l2-9T("
  b"#lU3($f;!l?5Je|&LCz2gdb)CGdSk~r7Y(GSsdp9>J{e!9VzAk;h*LK(HQ0dy%^>JQ5)s~ViM*7q7&u;Ck*BRn)u}bk@)2S(%$6(?b_u5$lm1v"
  b"*3IPs!p-FYrN!j|%e3YJr4!}>DT?I*18C&|gY@G81ES*r^Ks(=sutn_SrFm@lo;XxLJ;BsiV@-gi4o!f%n0HEy9nX|X5HZdR^8zNz}n#fKiS~{"
  b"vclm3vBKd2&8y)7zN_H@IoaR=YGU94-^|tlim=uJ)Em|TzZ=#8r}WhUc;?jsC*0KmDBRTn7x&cx#?RFO%W2gCylK?|uxZr+v}x4=)K=92+f3B~"
  b"CeYLYeoEB=MMu>EjkDAN3R~0xFI3b4FkRFErAE{N`#jVE{s`0ouKv>j)mGL4{VLS~RLj!=P0P~(M9b3wBc0O$hw0J*fa%f!(>Kxq$2Zae%Qw;i"
  b">m<?vlJU_2{npU|?$*%(<<`*wbkorRGzZZEjR?>Ij0n&HYVXehY46Vgh1kylY}n5M04L7@_9o8(^(M~&y%f&@l=sd7jQ7p~h4;<@9Q4is=dR8H"
  b"e<RKTl@`tcJQ2<Tt{Tn(w+YSxgxJji{B_I$?RCrnbZX22S!&Dy4qD6spHs{M{aefd`8v!2ARf#CpB&5q<YvnOXi>`n`WedszSqeCSggqbfYrzW"
  b"^TEggGFZa_!%@QlH9^AxPBg;-WHrM9zcj-EmJ-7OCk(>@2gSkx;=jTHbicv@n7+aRR5Zf@GeW`vI~~FS7?8mM7c#;DlRm%!J`unHG&tu0B6g7h"
  b"A$E}gZz|>in<3@_`yu85l_BN<lp*E;h)$3Jhfa_Ig-(zG)gR^ofliPCK0J^CVK0yYU@wpXQXA$0r!9~HCM=Kv<QnDyG%b(;=_`-{TQ86SA}o*r"
  b"AuNyq<8+S!;dGAy;B=1xL+RxK$Jven#@UVmBH4}sA=!=rMA(i2s?3f7W#r`nQsm_U9@&loC(e!m!r6`ig3XQrq|A;1KG=={$jgoaN6L-?mIiYJ"
  b"S)1hnl;&~+)|TY~JB#H3!S`|lh3j$y!uN6m1dfOSv3TSGxhjJJw<?1HuVv%`v?_xExA1}iweW%gEMepUvhacd;3a|qk~x6^YZ`$8G8cgX2dLu#"
  b"0;uBwvVVC2jY)X{!_MOY=6T}**!On<Gxv7^SN3-SBI|MiA?tDhAnS4g8S8QZZ-n9j9_w-e9qV!d9P4rc8|!iboa%1@o$7A^!t8GWh9Tksej(xk"
  b"cOl{dVj<!IWFg`Kq9Eb{l_25)h9Kerh#=wt1t8)9{U721_8;N_@E_s<>mT9)a=dQ=alCH<Z@g~-ZM<&*YrJm(D5`G(OPy~4N}X>3lACV<ikoi%"
  b"C7W*nBb#plBAagk5E<eD37T&K?ik_$<{07u${6AS%oySU)tPSr)0uApN1bm0MxAc~M4fK|`<rh84VrHOjGJ!(+Tm>h*Wqme*5Pdd6jN*gs2*$q"
  b"Nw(nuJhtHhH@4vcGq&LY1mocWz_Z~2{NmvOxU=B_!_I2~!p>^}?&9GA9nNb3?c(79Ld|OdK+S6bs<Yt%gu-h9sk7k$r@?Ch!@z3+Sh3*&zRqg_"
  b"fWm75$iQm>$G~d=M89hRkBVvmqCsf^m-yfTEaBh*t?Xw3H{fRhw%%s}bk=48D%EBIh16yNOwncmNrT`4#)04g`om@cc~3(D&hbJ4&GAA3%<)12"
  b"WUWB~W352}Vy!^|U9CX@kxfAXvMfOXx#U0r6y!hwIO9M8%6!`aur${JEil&s9x&Gd4=~pOWFH>^F&rNOFB~5MEF2#JDI6aG_A1u_%-<dXncN-$"
  b"m)sr!l-wQxk=z~usC6CzBoo&G%xBjD$q?582+bV<{0-Lu#SPa1;#?g8g<2f}7g`+w?2jA)>yI1(>W>@&=#Lx$>Qx*8=~Wy7=T#g5=2aX4fnU}E"
  b"tX|durC!znpI+7h=Y1Lh=6xCgd3_oIczqfHXM7p~W_%g}WqcX|+E&&9l}FYAQ)n3hQfL_gQD_+fPiPqd9XHkisV5l$s3#c#peGptqbC^wq9+*v"
  b"_$$@{@hjE=;w#nx+$+`r_$bx^$c<wIT`AT9NGa9<<S5nw<0#ev4dNI93*s073gQ?65hm6F2jUn32I3e2t-lxntG^fls=pWkq`w#eroR{gjv&?n"
  b"g`gM#eV`ZtfS?!wV4fHOSe_UGdmq*TXdl)Aw3iqGu9p}A+m;vsaw66NZI&1TYnB)RWR@5Kk(C$$kChk!j+Gbzh?N)t93R#J6d%?B4IkD4_#V~)"
  b"XO<WN)|MCnua_7BjFlJxi<KAw)Rq_liIo@u)0P+kyNzQ5vyEc|qzcvnSqatw3wsv<3VRm;2zwU+2YVL*h4<9~neWvBhws$^n(Wm9$5UeiZ0^+o"
  b"qwUoJjO^6`IvW=OIU5%NTly9OS^5?MdFIstWzrS_T+$W+VbT@>UeXo;8sOCd<KNW*(BIVoVzL$iw6PWe;jk6~->?<|-{RE)*svA>JFpf3Gq4r`"
  b"m#-E9j;|I0yRH@igx}QxeBadpVBggNV&ByPxv>@jHn0`}G_V!{-LMt`k*^j3kFOR1wXPNc+OQS@+tbwnTxb;mTWA#lXAffo&kGX)%L@|$PlnY2"
  b"PKMP1F4bZKEY)HIro0gWZMhKv<4e^6(M#0<4SdxBqe|5Q^P>>~@uLv|j7rr3eM;2<prR20TT0ad#h4KRjFk}qhm{cl&PUY&xJT6iPDj-NL`T&D"
  b"IfW4cDM!@-B1hE$6Gznn+K3SWTZa(=HHZ-b`)3gW$Vw3b$4U_aqeu|}qDT<|n@AA>pGXk_0x=N*0WlE)05K5(+b$6S*DetO)h-bMvn&w-u`Ce*"
  b"$1o8A#xM~9Mi>zRY#I>(K7V2Z^nGFjyLw^+{$AAq&xc|Is()ewDSl!Da)n|8?=RH>twaz3>E_e{ks1&IXyw!aE#K4uFZB-r6VKEELwaEYO48H;"
  b"scvBd_PP%NlF-xvS7BiTe$UhaT6GTrEW*?Q^}*Bu)>97wuu%^Ihr!eVq_NZi6^UU3*#!>)paKs8LjVr}53<w&iB=8)P*V;8YMu=N4V(=DpPLN<"
  b"XqycId6^9XX%h_rzzhum<O>Y}b_)#w-U1B)?*I(}Nc{`}Z2SxX)bk7hFY^om`0@+^9P$hSK>pJKE$|Eh7U>KD@a7Bw)mqd66lnAS6KM1R5oq)P"
  b"5NPxO?ZEQ@=)m&;wY~EIF4yt^i=y%Xu8`9K`D^k33FFTJ^y1F}@8Zt^>*CJ=CGXM!c;L?g9q-ZsaNy4Y5AV_e5P04I4)4+dHFw?sV&KmKc5L1N"
  b"Vc^dJnrq$wnQPtv5Z=!L3Es~E{@u?3`rXd~t@7Idtn%9ctMc0br1IMUsq)(ZsPfwYrt;eWrSjVVGZfkY4h>oZ$>P}niwIf+M1<J@K!n)<3xU}H"
  b"27%cCnL5t_kvh)-bvn-h4|CZ7VmZ$NBudf&Q8~{63`)`gk!#ri2ujich-=vZIyuh)K5E$jL2B6mifh>bKWf<kV_?|;Utrk)DqYzCBwg76gf`Cs"
  b"d^XPkU^dSIO*YQ~(?-$(0XEM8*G$;})=b#|*EP=p&^6Biu1(nh`A*pY(ofj{(oER^_fFXW&`j9?_D<OVnJ?J@;v~-j)FjUV1|-h`_#@8&WfIu{"
  b"U=rB?a}e18JP_FcIuO|awKdWKr!~?6*)-At%QVsfYx~#$YWvs#X#3azX8YIxWBb?u4*A#s4f)srpZM4Sm-yHKVEEVodiK}=c=p%;arW2%b@tc*"
  b"a`xB&QS{gVOZ3<PPxROTP4w6RO!U|Q3i;Ro3HjIn2l?0l2Km?kW%$?tnE2QLWcb(sV))nqVffep3*y)S<=@x<v({Myw&hs^x#C#^S4zSGj_20^"
  b"uG`T8eWzIipxe;_w6)g&AhXv1kFeJOjj-1Mhp^WG_mkHErDN9sqhr?qp<~wopkvnnonzMkmaJI=*`Zkj<Hykf;>Xbe>73R8Mf}bI6Lwhx5^L4~"
  b"5o^`}wP@A=v}o1<tZ3E%M`+dnMrhUm4`|i^4rtZ@A7<77`D4}qwK3KJv@zBIvoY2HtTEOAu`$*FB^%ZN0dQFZ7Iawy9p=sf9OljemCDWmTu9Xb"
  b"f=bl@^Apto@)Okn8j{lhP*2VQ(VEf#jUmnfA0f^Gu^`R?JTTD#^)*-nLm<up8Di1^9!}B#k}1&v@=RC*<x0{39UIO8aY51ml|a$}0Y1_IDx%E+"
  b"lz!0w{j$&jH$~9^l0?w}$|}(S$_&u~RpiY9Th`D3=q1en@9xO~S=Pw_p&ZBn?y<=Ms)ES@r-I1=Zv4dnR>i~s$n(en*L=eOX?()~R(rz$6U4#*"
  b"iO0wR9<ay(+8e?E{u;sneHp?4zOBdsU2ez$m{iCCGGNF7^HazHjbF$CUR1~d!T!JiiN>=44C=)J4d=xHI!;pqV%^07DcZ#W-~F-xI{mT$x%;vJ"
  b"6#KFOIQp^x@7cuxHy@|~x6Q)=p_rxs3tXlE;IhL3Gj+oO6<DPJ&}qW~6k@{xGgZR@V*pSCdsD*!tNu>|O6Q~i`ccCHD*aCb0Oq6sF;&9>knv9g"
  b"Ue2Tdg3Y7=c~ipyKIBgWWm3Zd6Gg)T+(g3x7-ggYZbZWYvOL29dpW}ai62k{=Q+axi5H{*n>E7$s}rOE7>T0*2d|<4(5|8Y;jE$nROZ3~c;&(Y"
  b"Odp~E-X5X=zW2fb9N@wMvJ;{J=Z?Ywun?jEFAt&sQx2j4JO`oxmj<E$U<RT9l>?#xe*B>Tyxqb9TuQ<Lr9DmqT1vtJF6@{9Ea{j4E;+&h@I+1n"
  b"nl{1#LY$ZY9xIXn@Eno=${LaYEQG)T=~0mY!%vX_Avlo$`!$gO)iaR*X;#1iGgiO>+c8W7`&GaJja9$_4phJaj15c!HZe>CA638sdQ`vxnDdYT"
  b"R8qhJu$aLCF;Kt(lIoBEBIl3*K$yV+<ReT2{N#`T#pI9xAmoq$>En<9pW=`Jh})0=`A@(BtlE$O(Akgxnc0v4_)owAVIoWe1=o-O(M`Ysq|T54"
  b"V@<#TeaXK8*vP*Dti8Vhm=}-$r5M2hQ3$~SJKm1~1m2GTtOvmXmfep4U)_%YA{4;^&clxY!W+N=czeMCF&V%C`Ff84gKm!i0&R}~(H6h~"
 )
 assert len(raw)==7655*4
 for j in range(0,len(raw),4):
  v,a=divmod(int.from_bytes(raw[j:j+4],'little'),55)
  d=4
  if v>=comb(45,4):v-=comb(45,4);d=5
  t=[];i=44
  for l in range(d,0,-1):
   while comb(i,l)>v:i-=1
   t.append(E[i]);v-=comb(i,l);i-=1
  assert v==0
  yield tuple(reversed(t)),A[a]
class Design:
 order=(0,1,2,7,8,9,4,5,6,3)
 templates=('9017','0336','0323','9007','9067','0356')
 pivots={0:(7,8,9),1:(7,8,9),2:(7,8,9),3:(0,1,2,4)}
 cycles=2
 representatives=tuple(expand())
MODEL=Design()
MODEL.first={(1<<p)|(1<<s):1<<p for p,V in MODEL.pivots.items() for s in V}

def pair(left, right):
    return (1 << left) | (1 << right)




@cache
def positions(mask):
    return tuple(pos for pos in range(10) if mask >> pos & 1)


def permutations(model=MODEL):
    stop = 3 * model.cycles
    for shifts in product(range(3), repeat=model.cycles):
        perm = [model.order[3 * (pos // 3) + (pos + shifts[pos // 3]) % 3] for pos in range(stop)]
        perm.extend(model.order[stop:])
        table = [0]
        for pos in perm:
            table += [mask | (1 << pos) for mask in table]
        yield table


@cache
def short_prefixes(model=MODEL):
    result = {}
    for table in permutations(model):
        for template in model.templates:
            left, right, start, end = (table[1 << int(pos)] for pos in template)
            assert model.first[left | right] == left
            result[left | right, start | end] = left | start | end
    return result


def options(row, answer, model=MODEL):
    short = short_prefixes(model)
    hits = []
    for first in row:
        if first not in model.first:
            continue
        others = set(row) - {first}
        free = not first & reduce(or_, others, answer)
        for second in others:
            occupied = reduce(or_, others - {second}, answer)
            if (first, second) in short:
                drop = short[first, second]
                if not drop & occupied:
                    hits.append((2 if free else 3, first, second, drop))
                continue
            vacant = second & ~occupied
            if not free or not vacant:
                continue
            if second in model.first and (second < first or vacant != second):
                continue
            hits.append((0 if vacant == second else 1, first, second, first | (vacant & -vacant)))
    return tuple(item[1:] for item in sorted(hits))




def residual(row, prefix):
    return tuple(mask for mask in row if mask not in prefix[:2])




@cache
def numerator(patterns):
    if patterns == ((),):
        return (1,)
    groups = defaultdict(set)
    for bound, *rest in patterns:
        groups[bound].add(tuple(rest))
    suffixes = set()
    result = Counter()
    previous = ()
    for bound, new in sorted(groups.items()):
        suffixes.update(new)
        current = numerator(tuple(sorted(suffixes)))
        for degree, coeff in enumerate(current):
            result[degree + bound] += coeff
        for degree, coeff in enumerate(previous):
            result[degree + bound] -= coeff
        previous = current
    return tuple(result[index] for index in range(max(result) + 1))




GROUPS = ((3, 4, 5), (2,), (1, 7, 8), (0, 9, 6))
EMPTY = 1 << 10


def states(groups):
    transitions = [[], []]
    current = 0
    for group in groups:
        for parity in (0, 1):
            moves = transitions[parity]
            if len(group) == 1:
                moves.append(((1 << group[0], current + 1),))
                continue
            pivot, left, right = (1 << slot for slot in group)
            moves.append(((pivot, current + 1), (left, current + 2 + parity)))
            moves.append(((left, current + 4 + parity),))
            for color in (0, 1):
                moves.append(((right, current + 6 + color),) if parity == color
                             else ((pivot, current + 4 + color),))
            for color in (0, 1):
                moves.append(((right, current + 8),) if parity == color else ())
            for color in (0, 1):
                moves.append(((pivot, current + 8),) if parity != color else ())
        current = len(transitions[0])
    for moves in transitions:
        moves.append(())
    return transitions, current


MOVES, DONE = states(GROUPS)


@cache
def advance(possible, allowed, parity):
    result = possible if allowed & EMPTY else 0
    while possible:
        low = possible & -possible
        for mask, target in MOVES[parity][low.bit_length() - 1]:
            if mask & allowed:
                result |= 1 << target
        possible ^= low
    return result


@cache
def polynomial(family, projection=None):
    common = reduce(and_, family) | EMPTY
    leader = common if projection is None else projection | EMPTY
    assert leader & common == leader
    larger = tuple(drop | EMPTY for drop in family if drop | EMPTY != common)

    def step(state, same, earlier, alternatives, parity, symbol):
        allowed = common if symbol & common else symbol
        candidates = leader if symbol & leader else symbol
        smaller = advance(earlier, candidates, parity) | advance(1 << state, candidates & (symbol - 1), parity)
        bad = []
        for hidden, possible in zip(larger, alternatives):
            if symbol & hidden:
                following = advance(possible, hidden, parity) | advance(same, hidden & ~allowed, parity)
            else:
                following = advance(possible, symbol, parity)
            bad.append(following)
        return advance(same, allowed, parity) if larger else 0, smaller, tuple(bad), parity ^ 1

    @cache
    def visit(state, same, earlier, alternatives, parity):
        seen = []
        lines = []
        key = same, earlier, alternatives, parity
        while len(seen) < 2 or seen[-2] != key:
            seen.append(key)
            same, earlier, alternatives, parity = key
            if state == DONE:
                valid = not earlier >> DONE and not any(value >> DONE for value in alternatives)
                line = [int(valid)]
            else:
                line = [0]
                for symbol, target in MOVES[parity][state]:
                    suffix = visit(target, *step(state, *key, symbol))
                    if len(line) <= len(suffix):
                        line += [0] * (len(suffix) + 1 - len(line))
                    for degree, weight in enumerate(suffix, 1):
                        line[degree] += weight
            lines.append(line)
            key = step(state, *key, EMPTY)
        result = [0] * (len(lines) + max(map(len, lines)) + 1)
        for shift, line in enumerate(lines):
            for degree, weight in enumerate(line, shift):
                result[degree] += weight
                if shift + 2 < len(lines):
                    result[degree + 2] -= weight
        while result and not result[-1]:
            result.pop()
        return tuple(result)

    result = visit(0, int(bool(larger)), 0, (0,) * len(larger), 0)
    visit.cache_clear()
    return result


def evaluate(coefficients, ground):
    return sum(coefficients[degree] * comb((ground - degree) // 2 + 10, 10)
               for degree in range(ground % 2, min(ground + 1, len(coefficients)), 2))




def triple(labels):
    left, middle, right = labels
    if middle % 2 == right % 2:
        return left, middle, right
    if left % 2 == right % 2:
        return middle, left, right
    return right, left, middle




def roles(labels):
    left = triple(labels[:3])
    middle = triple(labels[4:7])
    right = triple(labels[7:])
    return right[0], middle[0], labels[3], *left, right[2], middle[1], middle[2], right[1]




SHORT = short_prefixes(MODEL)
REVERSE = {(first, second) for first, second in SHORT
           if MODEL.first[first] == 4 and MODEL.first.get(second) == 2}


def start(first, second):
    return (second, first) if (first, second) in REVERSE else (first, second)


def eligible(row, answer):
    full = tuple(head for head in options(row, answer, MODEL) if head[1::-1] not in SHORT)
    if full:
        return full
    partial = []
    for first in row:
        for second in row:
            if (first, second) not in SHORT:
                continue
            busy = reduce(or_, (edge for edge in row if edge not in (first, second)), answer)
            drop = SHORT[first, second] & ~busy
            if drop & MODEL.first[first] and drop.bit_count() == 2:
                partial.append((first, second, drop))
    return tuple(sorted(partial))


def initial():
    terms = defaultdict(set)
    for image in permutations(MODEL):
        for masks, answer in MODEL.representatives:
            terms[tuple(sorted(image[edge] for edge in masks))].add(image[answer])
    result = {}
    for row, answers in sorted(terms.items()):
        common = eligible(row, reduce(or_, answers))
        selected = {}
        groups = defaultdict(list)
        for answer in sorted(answers):
            head = eligible(row, answer)[0]
            if common and common[0][2].bit_count() >= head[2].bit_count():
                head = common[0]
            selected.setdefault(head[2], head)
            groups[head[2]].append(answer)
        result[row] = tuple((selected[drop], tuple(groups[drop])) for drop in sorted(groups))
    return result


@cache
def price(drop):
    return evaluate(polynomial((drop,)), 723)


def cover(targets, choices, size):
    alternatives = []
    for group in combinations(sorted(set().union(*choices)), size):
        if len({edge for edge, drop in group}) != size:
            continue
        selected = set(group)
        if not all(selected.intersection(trial) for trial in choices):
            continue
        private = sum(any(is_private and set(trial) & selected == {candidate}
                          for is_private, trial in zip(targets, choices)) for candidate in selected)
        alternatives.append((-private, sum(price(drop) for edge, drop in group), group))
    return min(alternatives)[2] if alternatives else None


def clusters(rows):
    members = defaultdict(list)
    for row, routes in rows.items():
        for head, answers in routes:
            if head[2].bit_count() == 2:
                members[head].append((row, answers))
    used = set()
    result = {}
    for head, targets in sorted(members.items()):
        choices = []
        for row, answers in targets:
            trial = []
            remaining = residual(row, head)
            for edge in remaining:
                occupied = reduce(or_, (mask for mask in remaining if mask != edge), reduce(or_, answers))
                free = edge & ~occupied
                if free and frozenset(head[:2] + (edge,)) not in used:
                    trial.append((edge, head[2] | (free & -free)))
            choices.append(trial)
        private = [len(rows[row]) == 1 for row, answers in targets]
        for size in range(1, 6):
            selected = cover(private, choices, size)
            if selected:
                break
        assert selected
        for edge, drop in selected:
            used.add(frozenset(head[:2] + (edge,)))
        for (row, answers), trial in zip(targets, choices):
            result[row, head] = head + min(set(selected) & set(trial), key=lambda item: (price(item[1]), item))
    return result


def tail(row, head):
    return tuple(edge for edge in row if edge not in head[:2] and not (len(head) == 5 and edge == head[3]))


def foldable(row, head, answers):
    first, second = head[:2]
    return (first, second) not in SHORT and not (first | second) & reduce(or_, tail(row, head) + answers)


def cost(row, head, answers):
    return price(head[0] | head[1] if foldable(row, head, answers) else head[-1])


def witnesses(graph):
    matching = {}

    def assign(key, visited):
        for row in graph[key]:
            if row not in visited:
                visited.add(row)
                if row not in matching or assign(matching[row], visited):
                    matching[row] = key
                    return True
        return False

    for key in sorted(graph, key=lambda item: len(graph[item])):
        if not assign(key, set()):
            raise ValueError('missing first route for query product')
    return matching


def fourth(rows, moved):
    used = {frozenset(head[:2] + head[3:4]) for routes in rows.values()
            for head, answers in routes if len(head) == 5}
    required = {tail(row, head) for row, routes in rows.items() for head, answers in routes[1:]}
    groups = defaultdict(dict)
    flexibility = Counter()
    for row, routes in rows.items():
        if len(row) != 5 or len(routes) != 1 or row in moved:
            continue
        (head, answers), = routes
        if len(head) != 3:
            continue
        remaining = tail(row, head)
        for edge in remaining:
            if frozenset(head[:2] + (edge,)) in used:
                continue
            free = edge & ~reduce(or_, (mask for mask in remaining if mask != edge), reduce(or_, answers))
            while free:
                target = head[2] | (free & -free)
                groups[head + (edge, target)][row] = len(answers) + 1
                flexibility[row] += 1
                free &= free - 1
    keep = {}
    for row, routes in rows.items():
        key = tail(row, routes[0][0])
        if key in required:
            entry = (flexibility[row], row)
            keep[key] = min(entry, keep.get(key, entry))
    reserved = {row for count, row in keep.values()}

    def saving(item):
        head, members = item
        volume = sum(count for row, count in members.items() if row not in reserved)
        return (volume - 2) * price(head[2]) - (volume - 1) * price(head[-1])

    for head, members in sorted(groups.items(), key=saving, reverse=True):
        support = frozenset(head[:2] + head[3:4])
        if support in used:
            continue
        chosen = [row for row in members if row not in reserved]
        if sum(members[row] for row in chosen) <= 2:
            continue
        for row in chosen:
            rows[row] = ((head, rows[row][0][1]),)
        used.add(support)
        reserved.update(chosen)


@cache
def schedule():
    raw = initial()
    extra = clusters(raw)
    rows = {row: tuple((extra.get((row, head), head), answers) for head, answers in routes)
            for row, routes in raw.items()}
    graph = defaultdict(dict)
    private = {}
    heads = set()
    for row in sorted(rows, key=lambda item: len(rows[item])):
        for head, answers in rows[row]:
            heads.add(head)
            graph[tail(row, head)][row] = head
            if len(rows[row]) == 1:
                private.setdefault(head, row)
    assert set(private) == heads
    locked = set(private.values())
    choices = {}
    for row, routes in rows.items():
        if len(routes) != 1 or row in locked:
            continue
        (head, answers), = routes
        choices[row] = [head]
        for alternate in eligible(row, reduce(or_, answers)):
            key = tail(row, alternate)
            if alternate in heads and key in graph and row not in graph[key]:
                choices[row].append(alternate)
                graph[key][row] = alternate
    matching = witnesses(graph)
    for row, key in matching.items():
        if len(rows[row]) == 1:
            rows[row] = ((graph[key][row], rows[row][0][1]),)
        else:
            rows[row] = tuple(sorted(rows[row], key=lambda route: tail(row, route[0]) != key))
    for row, candidates in choices.items():
        if row not in matching:
            answers = rows[row][0][1]
            best = min(candidates, key=lambda head: cost(row, head, answers))
            rows[row] = ((best, answers),)
    assert {tail(row, routes[0][0]) for row, routes in rows.items()} == set(graph)
    moved = {}
    for row, routes in rows.items():
        if len(routes) == 1 and row not in locked:
            (head, answers), = routes
            if foldable(row, head, answers):
                moved[row] = head[:2]
    fourth(rows, moved)
    prune(rows)
    assert {tail(row, routes[0][0]) for row, routes in rows.items()} == {
        tail(row, head) for row, routes in rows.items() for head, answers in routes}
    return rows, moved


@cache
def levels():
    rows, moved = schedule()
    second = defaultdict(set)
    third = set()
    for routes in rows.values():
        for head, answers in routes:
            second[head[:2]].add(head[2])
            if len(head) == 5:
                third.add(head)
    levels = {prefix: tuple(sorted(drops, key=lambda drop: (drop.bit_count(), drop)))
              for prefix, drops in second.items()}
    assert len({frozenset(prefix) for prefix in levels}) == len(levels)
    assert len({frozenset(head[:2] + head[3:4]) for head in third}) == len(third)
    assert set(SHORT) <= levels.keys() and len(REVERSE) == 3
    assert {first for first, other in levels.keys() - SHORT.keys()} == set(MODEL.first)
    for prefix in SHORT:
        first, other = start(*prefix)
        previous = MODEL.first[first]
        assert not previous & other
        for drop in levels[prefix]:
            assert drop & previous == previous and drop != previous
            previous = drop
    return levels, third, set(moved.values())


@cache
def census():
    rows, moved = schedule()
    levels_by_prefix, third, deeper = levels()
    terms = Counter()
    families = Counter()
    for first in MODEL.first:
        terms[first] -= 1
    for prefix, drops in levels_by_prefix.items():
        first, other = start(*prefix)
        if prefix in SHORT:
            terms[MODEL.first[first]] += 2
            terms[drops[-1]] -= 1
        else:
            terms[first] += 1 + len(drops)
            for drop in drops:
                terms[drop] -= 1
            if prefix in deeper:
                terms[drops[0]] += 1
                terms[first | other] -= 1
    for first, other, source, edge, target in third:
        terms[source] += 2
        terms[target] -= 1
    for row, routes in rows.items():
        drops = []
        for head, answers in routes:
            final = head[0] | head[1] if row in moved else head[-1]
            terms[final] += len(answers)
            drops.append(final)
        assert len(drops) == len(set(drops))
        for size in range(1, len(drops) + 1):
            for family in combinations(sorted(drops), size):
                families[family] += (-1) ** (size + 1)
    return terms, families


def stages(ground):
    terms, families = census()
    second, third, deeper = levels()
    main = sum(count * evaluate(polynomial((drop,)), ground) for drop, count in terms.items())
    for first, other in deeper:
        parents = second[first, other]
        if len(parents) == 2:
            same = (first | other, parents[1])
            main -= evaluate(polynomial(same, first), ground) - evaluate(polynomial(same), ground)
    terminal = sum(count * evaluate(polynomial(key), ground) for key, count in families.items())
    return main, terminal


@cache
def residuals():
    return {tail(row, routes[0][0]) for row, routes in schedule()[0].items()}




@cache
def signatures(order):
    images = {pair(left, right): pair(order[left], order[right])
              for left, right in combinations(range(10), 2)}
    result = defaultdict(set)
    for terms in residuals():
        edges = sorted(images[edge] for edge in terms)
        for size in range(2, len(edges) + 1):
            included = edges[:size]
            slots = tuple(sorted(set().union(*(positions(edge) for edge in included))))
            incidence = tuple(tuple(slots.index(pos) for pos in positions(edge)) for edge in included)
            result[slots].add(incidence)
    return result


@cache
def orthants():
    unions = defaultdict(set)
    for word in range(1 << 10):
        colors = tuple(word >> slot & 1 for slot in range(10))
        order = tuple(value // 2 for value in roles([2 * index + bit for index, bit in enumerate(colors)]))
        low = [0]
        for left, right in zip(colors, colors[1:]):
            low.append(low[-1] + int(right <= left))
        for slots, patterns in signatures(order).items():
            visible = tuple(colors[pos] for pos in slots)
            coords = [0, *(low[pos] for pos in slots), low[-1]]
            bounds = tuple(right - left for left, right in zip(coords, coords[1:]))
            for pattern in patterns:
                unions[pattern, visible].add((bounds, colors[-1]))
    return unions


def minimal(patterns):
    high = sum(16 << (5 * slot) for slot in range(len(next(iter(patterns)))))
    packed = []
    selected = []
    for bounds in sorted(patterns, key=sum):
        code = sum(value << (5 * slot) for slot, value in enumerate(bounds))
        limit = code + high
        if any((limit - other) & high == high for other in packed):
            continue
        packed.append(code)
        selected.append(bounds)
    return tuple(sorted(selected))


@cache
def product_weights(parity):
    result = Counter()
    for (pattern, visible), requirements in orthants().items():
        patterns = {(*bounds[:-1], bounds[-1] + int(not parity or last)) for bounds, last in requirements}
        for degree, weight in enumerate(numerator(minimal(patterns))):
            if weight:
                result[len(visible), degree] += weight
    return result


def product_count(ground):
    return sum(coeff * comb(ground // 2 + slots - degree, slots)
               for (slots, degree), coeff in product_weights(ground % 2).items() if degree <= ground // 2)


BLOCK = 32768


def pivot_choices(length):
    if length >= 4:
        return length
    return int(length == 3)


@cache
def shapes(ground):
    anchors = Counter()
    columns = Counter()
    pairs = [0] * (ground + 1)
    suffix = [0] * (ground + 1)
    totals = [0] * (ground + 1)
    for size in range(2, ground + 1):
        pairs[size] = pairs[size - 1] + (size - 1) // 2
        suffix[size] = suffix[size - 1] + pairs[size - 1]
        totals[size] = totals[size - 1] + suffix[size - 2]
    for size in range(3, ground - 6):
        outside = ground - size - 1
        left = 3 * pivot_choices(outside - 4) + pivot_choices(outside - 3)
        left += sum(pivot_choices(length) for length in range(outside - 4))
        right = (outside - 4) // 2 + comb((outside - 3) // 2, 2)
        center = comb(outside - 4, 2)
        ways = comb(outside, 6)
        for offset in range(size - 2):
            choices = (size - 1 - offset) // 2
            length = size - 1 - choices
            for pivot, groups in ((3, left), (0, right), (1, center)):
                anchors[pivot, length] += choices * groups
                columns[pivot, length] += choices * ways
    for length in range(1, ground - 8):
        anchors[2, length] = totals[ground - length - 3]
        columns[2, length] = comb(ground - length - 1, 8)
    for pivot in MODEL.pivots:
        assert sum(length * count for (slot, length), count in columns.items()
                   if slot == pivot) == comb(ground, 10)
    assert all(0 < anchors[key] <= count for key, count in columns.items())
    return anchors, columns


@cache
def stripes(ground, block):
    anchors, columns = shapes(ground)
    return {key: (groups + (columns[key] - groups) // block, columns[key])
            for key, groups in anchors.items()}


def allocate(ground, block, budget):
    chunks = {}
    total = 0
    upgrades = []
    for (pivot, length), (tables, columns) in stripes(ground, block).items():
        benefit = len(MODEL.pivots[pivot]) * (tables * block + columns)
        start = (length + 9) // 10
        chunks[pivot, length] = start
        total += tables * table_rows(length, start)
        for current in range(start, (length + 13) // 14, -1):
            increase = tables * (table_rows(length, current - 1) - table_rows(length, current))
            upgrades.append((Fraction(benefit, increase), current, pivot, length, increase))
    assert (total - 1) * block + 1 <= budget
    for ratio, current, pivot, length, increase in sorted(upgrades, reverse=True):
        if chunks[pivot, length] == current and (total + increase - 1) * block + 1 <= budget:
            chunks[pivot, length] -= 1
            total += increase
    return chunks


def layout(ground, block, chunks):
    allocated = reads = inputs = prep = 0
    for (pivot, length), (tables, columns) in stripes(ground, block).items():
        count = chunks[pivot, length]
        rows = table_rows(length, count)
        consumers = len(MODEL.pivots[pivot])
        allocated += tables * rows
        reads += consumers * tables * count
        inputs += consumers * columns * count
        prep += columns * (rows - count - length)
    return (allocated - 1) * block + 1, reads, inputs, prep



def table_rows(s,k):
 d,r=divmod(s,k)
 return (k+r)<<d

def saved(h):
 H=h-8
 p=[comb(i+4,4) for i in range(H+1)]
 qa=0
 for n in range(H//2+1):
  coeff=comb(n+2,2)
  for u in range(n+1):
   for alpha in range(2):
    for beta in range(2):
     i=H-2-2*n-u-alpha-beta
     if i>=0:qa+=coeff*(n+beta-u)*(p[i]-(p[i-u-1] if i>u else 0))
 z=[0]*(H+1)
 for i in (3,5):
  if i<=H:z[i]=1
 for d in [1]*7+[2,3,3]:
  for i in range(d,H+1):z[i]+=z[i-d]
 return qa,z[-1]
def triple(v):
 l,m,r=v
 if m%2==r%2:return l,m,r
 if l%2==r%2:return m,l,r
 return r,l,m
def check(h):
 fibers=[{},{}]
 for d in combinations(range(h),10):
  p,u,v=triple(d[:3]);b=d[3];a,r,t=triple(d[4:7]);q,c,j=triple(d[7:])
  for z,x,y,key in [(0,q,a,(p,u,v,b,r,t,c,j)),(1,b,q,(p,u,v,a,r,t,c,j))]:
   X,Y=fibers[z].setdefault(key,(set(),set()))
   X.add(x);Y.add(y)
 vals=tuple(sum(max(0,len(x)-len(y)) for x,y in d.values()) for d in fibers)
 assert vals==saved(h),(h,vals,saved(h))
 return vals

from math import comb
from collections import Counter
from functools import cache
P=(1<<61)-1
def build(h,k=10,mode=2):
 nodes=[]
 cfg=[{0:((),None)}]+[{} for i in range(k)]
 for m in range(h):
  up=[cfg[0]]
  for j in range(1,k+1):
   A,B=cfg[j],cfg[j-1]
   carry=None;D={};i=0
   while i<=max(max(A,default=-1),max(B,default=-1)) or carry:
    S=[]
    if i in A:S.append(A[i])
    if i in B:S.append(((m,)+B[i][0],B[i][1]))
    if carry:S.append(carry)
    if len(S)%2:D[i]=S.pop(mode if len(S)==3 else 0)
    if S:
     nodes.append((i+1,*S));carry=((),len(nodes)-1)
    else:carry=None
    i+=1
   up.append(D)
  cfg=up
 return nodes,cfg[k]
def inputmap(n):
 r=n.bit_length()-1;q=n-(1<<r)
 def rec(a,i):
  if a>=q:return i
  if a+(1<<i)<=q:return (r,i,i)
  return (i-1,rec(a,i-1),rec(a+(1<<(i-1)),i-1))
 return rec(0,r)
def match(slots,root,nodes):
 bag={b:[x] for b,x in root.items()}
 K=Counter()
 def collect(z):
  if type(z) is int:K[z]+=1
  else:collect(z[1]);collect(z[2])
 collect(slots)
 use={}
 for i in range(max(K.keys()|bag.keys()),-1,-1):
  B=bag.get(i,[]);use[i]=[]
  while B and K[i]:
   use[i].append(B.pop());K[i]-=1
  if i:
   K[i-1]+=2*K[i]
   for t,j in B:
    m,x,y=nodes[j];assert m==i
    for a,b in (x,y):bag.setdefault(i-1,[]).append((t+a,b))
  else:assert not B and not K[i]
 def get(z):
  if type(z) is int:
   if use[z]:return use[z].pop()
   z=(z-1,z-1,z-1)
  return (z[0],get(z[1]),get(z[2]))
 return get(slots)
@cache
def route_check(h,k=10,test=False):
 mode=1 if h in (17,1143) else 2
 seed=95
 def shuffle(w):
  nonlocal seed
  for i in range(len(w)-1,0,-1):
   seed=(1664525*seed+1013904223)%(1<<32)
   a=seed%(i+1)
   w[a],w[i]=w[i],w[a]
 N=comb(h,k);M=comb(h-2,k-2)
 nodes,root=build(h,k,mode)
 route=match(inputmap(N),root,nodes)
 powers=[pow(37,73*i+59,P) for i in range(N.bit_length())]
 slots=[[] for j in nodes];E=[[] for _ in range(h)]
 sig=[1];size=[N];ops=[(0,0,0)]
 table={1:0}
 stats=Counter()
 def gate(op,a,b,m,s):
  j=len(sig);ops.append((op,a,b));sig.append(s);size.append(m)
  if s in table:stats['duplicate',op]+=1
  if (1-s)%P in table and j>2:stats['opposite',op]+=1
  table[s]=j
  return j
 def send(pair,j):
  t,b=pair
  for l in t:E[l].append(j)
  if b is not None:slots[b].append(j)
 def split(j,i,t):
  z=sig[j]*powers[i]%P
  return gate(-2-i,j,0,size[j]-t,(sig[j]-z)%P),gate(2+i,j,0,t,z)
 def volume(p):
  if len(p)==2:return (1<<nodes[p[1]][0]) if p[1]!=None else 1
  return volume(p[1])+volume(p[2])
 top=0
 def go(p,j):
  nonlocal top
  if len(p)==2:send(p,j);return
  i,a,b=p
  u,v=split(j,i,volume(b))
  if i==len(powers)-1:top+=sig[v]
  go(a,u);go(b,v)
 go(route,0)
 inputs=powers[:-1]+[top%P]
 def contained(w,v):
  todo=list(w);seen=set()
  while todo:
   a=todo.pop()
   if a==v or a in seen:continue
   if a<v:return False
   seen.add(a);op,b,c=ops[a]
   todo.append(b)
   if op==1:todo.append(c)
  return True
 def fold(w,label=False):
  if len(w)==1:return w[0]
  s=sum(sig[e] for e in w)%P
  if s in table:
   v=table[s]
   assert size[v]==sum(size[e] for e in w)
   assert contained(w,v),(v,ops[v],len(w),label)
   stats['skip',label]+=1
   return v
  if label:shuffle(w)
  for attempts in range(64):
   t=0;err=False
   for i,j in enumerate(w):
    t=(t+sig[j])%P
    if i and (t in table or (1-t)%P in table):err=True;break
   if not err:break
   shuffle(w)
  else:stats['badprefix']+=1
  j=w[0]
  for i in w[1:]:j=gate(1,j,i,size[j]+size[i],(sig[j]+sig[i])%P)
  return j
 for i in range(len(nodes)-1,-1,-1):
  if not slots[i]:continue
  d,a,b=nodes[i];u,v=split(fold(slots[i]),d-1,sum(size[z] for z in slots[i])//2)
  send(a,u);send(b,v)
 if not test:del slots,nodes
 cut=len(ops)
 labels=[fold(L,True) for L in E]
 assert all(size[j]==comb(h-1,k-1) for j in labels)
 assert all(key==('skip',False) for key in stats),stats
 assert len(table)==len(ops)
 for i,t in enumerate(inputs):
  for z in (t,(1-t)%P):
   assert z not in table or table[z] in (1,2) and i==len(inputs)-2
 assert min(size[1:])>0 and max(size[1:])<N
 assert all(t!=M and t!=N-M for t in size)
 for i in range(N.bit_length()):
  t=(N>>(i+1))*(1<<i)+max(0,N%(2<<i)-(1<<i))
  assert M not in (t,N-t)
 del table,sig
 obs=[0]*cut;secure=bytearray(cut)
 for t,L in enumerate(E):
  for w in L:
   assert not obs[w]>>t&1
   obs[w]|=1<<t;secure[w]=1
 def transfer(u,v,x):
  if obs[u]&v:stats['overlap']+=1
  obs[u]|=v; secure[u]|=x
 j=cut-1
 while j>2:
  op,a,b=ops[j]
  if op==1:
   transfer(a,obs[j],secure[j]);transfer(b,obs[j],secure[j])
  else:
   assert op>1 and ops[j-1]==(-op,a,0)
   transfer(a,obs[j]|obs[j-1],secure[j]&secure[j-1]);j-=1
  j-=1
 assert not stats['overlap']
 assert all(secure[3:]) and all(obs[3:])
 if test:exhaust(h,k,N,ops,labels,route,nodes)
 return len(ops)-3,stats['skip',False]
def exhaust(h,k,n,ops,labels,route,nodes):
 # Independently list labels by expanding the formal rank map.
 output=[None]*n
 def emit(x,j,chosen):
  if j is None:
   assert output[x] is None and len(set(chosen))==len(chosen)==k
   output[x]=sum(1<<i for i in chosen);return
  d,a,b=nodes[j]
  emit(x,a[1],chosen+a[0])
  emit(x+(1<<(d-1)),b[1],chosen+b[0])
 def walk(p,x):
  if len(p)==2:emit(x,p[1],p[0]);return
  i,a,b=p;walk(a,x);walk(b,x+(1<<i))
 walk(route,0)
 assert len(set(output))==n and None not in output
 # Simulate all valid indices as packed truth vectors.
 mask=(1<<n)-1
 bits=[sum(1<<j for j in range(n) if j>>i&1) for i in range(n.bit_length())]
 V=[mask]
 for op,a,b in ops[1:]:
  if op==1:y=V[a]^V[b]
  else:y=V[a]&(bits[abs(op)-2]^(mask if op<0 else 0))
  V.append(y)
 for i,z in enumerate(labels):
  assert V[z]==sum(1<<j for j,v in enumerate(output) if v>>i&1)
def support(k):return frozenset(k[:2]+k[3:4])
def prune(rows):
 singles=defaultdict(list)
 quartic={frozenset(m) for m in rows if len(m)==4}
 for m,r in rows.items():
  if len(r)>1:continue
  h=r[0][0]
  singles[h[:3]].append(frozenset(m))
  if len(h)==5:singles[h].append(frozenset(m))
 triples={support(k):k for k in singles if len(k)==5}
 bad=set()
 for k,w in singles.items():
  v=support(k);common=frozenset.intersection(*w)
  if len(k)==5:
   if any(frozenset(x) in quartic and v<frozenset(x) for x in combinations(common,4)):bad.add(k)
  else:
   for x in common-v:
    z=triples.get(v|{x})
    if z and z[:3]!=k:bad.add(z)
 assert len(bad)==116
 for m,r in rows.items():
  if r[0][0] in bad:
   assert len(r)==1 and r[0][0][2].bit_count()==3
   rows[m]=((r[0][0][:3],r[0][1]),)
def subsets(s):
 return [frozenset(a) for i in range(len(s)+1) for a in combinations(s,i)]
def prefix_audit():
 D,V=schedule()
 levels2,third,deeper=levels()
 A={frozenset(p) for p in levels2}
 B={support(z):z for z in third}
 U={frozenset(m) for m in D if len(m)==4}
 by=defaultdict(list)
 possible=defaultdict(dict)
 guaranteed=defaultdict(set)
 def path(h,m):
  p=h[:2]
  if m in V:
   assert h[2]==levels2[p][0]
   return (p,p+(h[2],),p+(-1,),p+(-2,)) if len(levels2[p])==2 else (p,p+(h[2],),p+(-1,))
  return (p,h[:3],h)
 def mask(a):return sum(1<<z for z in a)
 for m,r in D.items():
  full=mask([i for h,a in r for i in a])
  for h,a in r:
   by[support(h)].append((h,m))
   p=h[:2]
   via=set(path(h,m))
   ext=set()
   if p in SHORT:
    ext.update(p+(d,) for d in levels2[p] if d&h[2]==d)
    ext.update((f,) for f in p if f in MODEL.first)
   else:via.add((p[0],))
   if m in V and len(levels2[p])==2:via.add(p+(-2,))
   if len(levels2[p])==2 and h[2]==levels2[p][1] and p in deeper:via.add(p+(-2,))
   for k in via|ext:
    possible[k][m]=full
    if len(r)==1 and k in via:guaranteed[k].add(m)
 def obs(k,M,s):
  on=unknown=0
  for n in [4-len(M),5-len(M)]:
   for t in combinations(s,n):
    m=tuple(sorted((*M,*t)))
    a=possible[k].get(m,0)
    if m in guaranteed[k]:on^=a
    else:unknown|=a
  return on&~unknown
 names=Counter();proofs=Counter()
 for k in possible:
  M=support(k)
  names[len(M)]+=1
  good=[frozenset(m) for m in sorted(guaranteed[k]) if obs(k,M,frozenset(m)-M)]
  assert good,('no witness',k)
  proofs['observed_rows']+=len(good)
  common=frozenset.intersection(*good)
  if len(M)==1:
   assert common==M
   continue
  for t in combinations(common,4):
   assert frozenset(t) not in U or not M<=set(t),('quartic',k,t)
  if len(M)==2:
   for x in common-M:
    head=B.get(M|{x})
    assert head is None or k in (head[:2],head[:3]) or k[-1]==-2 and head[:2]==k[:2] and head[2]==levels2[k[:2]][1],('cubic',k,head)
  for n in (2,3):
   for P0 in map(frozenset,combinations(common,n)):
    if P0==M:continue
    for h,u in by[P0]:
     if not M<=set(u) or (k in path(h,u) and len(D[u])==1):continue
     residual=set(u)-P0
     for x in residual if len(residual)==3 else [0]:
      t=residual-{x}
      for op in [0,1]:
       def ok(v):
        d=len(t&v)
        b=(d==1 if op else d>0)
        return (P0<=v and (b or x and x not in v))==(M<=v)
       # Keep one explicit separating query and a bit for a changed logical output.
       witness=next(((q,v,w) for q in good for w in subsets(set(u)-q) for v in subsets(M)
                   if not ok((q-M)|v|w) and obs(k,M,(q-M)|w)),None)
       assert witness is not None,('mixed',k,h,u,x,op)
       q,v,w=witness
       S=(q-M)|w
       mask0=obs(k,M,S)
       output=(mask0&-mask0).bit_length()-1
       assert output.bit_count() in (1,2) and not ok(S|v)
       proofs['mixed_trials']+=1
       if w:proofs['extra_ones']+=1
 return dict(names=dict(names),obligations=dict(proofs),total=len(possible),triples=len(B),quartics=len(U))
def rank(S):
 b={}
 for v in S:
  while v:
   z=v.bit_length()
   if z not in b:b[z]=v;break
   v^=b[z]
 return len(b)
def algebra():
 rows,moved=schedule()
 masks=sorted({z for m in rows for z in m})
 tags=[z for z in range(1024) if z.bit_count() in (1,2)]
 assert len(masks)==45 and all(z.bit_count()==2 for z in masks)
 names={x:1<<(10+i) for i,x in enumerate(masks)}
 # Fixed Boolean vectors, tested directly by rank.
 z=19;bits=(1<<256)-1
 Y={}
 for e in masks:
  y=0
  for _ in range(8):
   z=(1664525*z+1013904223)%(1<<32);y=(y<<32)|z
  Y[e]=y
 odd=set();private=set();res=set();choice=set();D=Counter();size=0
 for m,r in rows.items():
  assert len(set(m))==len(m) and len(m) in (4,5)
  a=[v for h,w in r for v in w]
  assert len(set(a))==len(a)
  size+=len(a)
  if len(m)==5:
   if len(a)==1:private.add(a[0])
   b=[i for i in a if i.bit_count()==1]
   if len(b)==1:private.add(b[0])
  change=reduce(and_,(Y[t] for t in m))^reduce(and_,(bits^Y[t] for t in m))
  for i in a:
   assert reduce(or_,m,i)==1023
   v=[i]
   for t in m:v=[x|t for x in v]+[x|names[t] for x in v]
   odd.symmetric_difference_update(v[:-1])
   D[i]^=change
  choice.add(tail(m,r[0][0]))
  for h,a in r:
   f,g=start(*h[:2])
   initial=MODEL.first[f] if h[:2] in SHORT else f
   assert not initial&g and initial&h[2]==initial and not h[2]&~(f|g)
   if len(h)==5:assert not h[2]&h[3] and h[2]&h[4]==h[2] and (h[4]^h[2])&h[3]==h[4]^h[2]
   v=tail(m,h);res.add(v)
   drop=f|g if m in moved else h[-1]
   assert not drop&reduce(or_,v+a)
 assert (len(rows),size,len(choice),len(moved))==(39099,68583,7579,26364)
 assert res==choice and odd=={1023} and private==set(tags)
 assert rank([D[i] for i in tags])==55
 assert all(any(len(m)==5 and a not in m and any(a in w for h,w in r) for m,r in rows.items()) for a in masks)
 return len(rows),size,len(res),55
def omit(d,t):return tuple(-1 if t>>i&1 else v for i,v in enumerate(d))
def project(d,t):return tuple(sorted(d[i] for i in positions(t)))
def replay():
 # Eleven targets in parallel; in each lane carry all eleven basis databases.
 h=11;N=comb(h,10);unit=(1<<N)-1;allbits=(1<<(N*N))-1
 targets=list(combinations(range(h),10))
 records=list(map(roles,targets))
 packed=[];groups,cols=shapes(h);seen=set()
 for p,partners in MODEL.pivots.items():
  C=defaultdict(dict)
  for j,d in enumerate(records):C[omit(d,1<<p)][d[p]]=1<<j
  G=defaultdict(list)
  for d,Z in C.items():
   q,a,b,f,u,v,l,r,t,c=d
   if p==0:key=max(a,r,t),c,l,r,t
   if p==1:key=b,min(q,c,l),r,t,c
   if p==2:key=max(f,u,v),min(a,r,t),r,t,c
   if p==3:key=b,u,v,a,q
   G[len(Z),key].append((d,Z))
  assert Counter(len(z) for z in C.values())=={s:n for (i,s),n in cols.items() if i==p}
  assert Counter(s for s,key in G)=={s:n for (i,s),n in groups.items() if i==p}
  for (s,key),stripe in G.items():
   assert s<=2
   word=None;columns=[]
   for d,Z in stripe:
    keys={pair(p,v):tuple(tuple(sorted((x,d[v]))) for x in sorted(Z)) for v in partners}
    if word is None:word=keys
    assert word==keys
    parity=[0]
    for x in sorted(Z):parity+=[y^Z[x] for y in parity]
    for z in parity:
     if z.bit_count()>1:
      assert z not in seen;seen.add(z)
    columns.append((d,parity))
   packed.append((word,columns))
 S,R,I,G=layout(h,BLOCK,{k:1 for k in cols})
 assert len(seen)==G and sum(len(w) for w,c in packed)==R
 assert sum(len(w)*len(c) for w,c in packed)==I
 sizes=[(len(next(iter(w.values()))),len(c)) for w,c in packed]
 assert min(sizes)==(1,1) and (sum(1<<d for d,c in sizes)-1)*BLOCK+1==S
 E=list(combinations(range(h),2));seed=1051
 Y={};T={}
 for e in E:
  v=t=0
  for j,H0 in enumerate(targets):
   seed=(1664525*seed+1013904223)%(1<<32)
   if seed>>31:v|=unit<<(j*N)
   if set(e)<=set(H0):t|=unit<<(j*N)
  Y[e]=v;T[e]=t
 def serve(query):
  first={f:defaultdict(int) for f in MODEL.first}
  for w,c in packed:
   for f,word in w.items():
    for j in range(N):
     address=sum(((query[e]>>(N*j))&1)<<i for i,e in enumerate(word))
     for key,V in c:first[f][key]^=V[address]<<(N*j)
  full={f:defaultdict(int) for f in MODEL.first}
  for f,c in first.items():
   for d,z in c.items():full[f][omit(d,f)]^=z
  gates=I-sum(map(len,full.values()))
  plan,moved=schedule()
  levels2,third,deeper=levels()
  cells={};sets={}
  def collapse(z,k):
   nonlocal gates
   drop=k[-1]
   if drop not in sets:
    ss=defaultdict(int)
    for i,d in enumerate(records):ss[omit(d,drop)]|=1<<i
    sets[drop]=ss
   a=defaultdict(int)
   for d,v in z.items():a[omit(d,drop)]^=v
   gates+=len(z)-len(a)
   cells[k]=[(d,sets[drop][d],v) for d,v in a.items()]
   return a
  for p,drops in levels2.items():
   f,g=start(*p)
   Z={}
   if p in SHORT and p[0] in MODEL.first and p[1] in MODEL.first and (p[0]&p[1]) in (128,256,512) and p not in REVERSE:
    assert len(drops)==1
    E2=MODEL.first[f]|MODEL.first[g]
    a=defaultdict(list);b=defaultdict(list)
    for source,k in [(first[f],a),(first[g],b)]:
     for d,v in source.items():k[omit(d,E2)].append((d,v))
    assert a.keys()==b.keys()
    for d,t in a.items():
     mul=g
     if len(b[d])<len(t):t=b[d];mul=f
     for key,v in t:Z[key]=v&query[project(key,mul)]
   else:
    source=first[f] if p in SHORT else full[f]
    Z={d:v&query[project(d,g)] for d,v in source.items()}
   gates+=len(Z)
   for drop in drops:
    merged=collapse(Z,p+(drop,))
    if p in SHORT:Z=merged
  for k in third:
   Z={d:v&query[project(d,k[3])] for d,s,v in cells[k[:3]]}
   gates+=len(Z);collapse(Z,k)
  for p in deeper:
   a=levels2[p];drop=p[0]|p[1]
   z=defaultdict(list)
   for d,s,v in cells[p+(a[0],)]:z[omit(d,drop)].append((s,v))
   other={s:v for d,s,v in cells[p+(a[1],)]} if len(a)==2 else {}
   cells[p]=[]
   for d,w in z.items():
    s=reduce(xor,(s for s,v in w));v=reduce(xor,(v for s,v in w))
    if s in other:assert other[s]==v
    else:gates+=len(w)-1
    cells[p].append((d,s,v))
  values=defaultdict(int);cache={};terms=terminal=0
  def pairg(t):
   if t not in cache:
    a,b=map(query.get,t);cache[t]=a|b,a^b
   return cache[t]
  for m,r in plan.items():
   previous={}
   for k,dest in r:
    w=tail(m,k)
    for d,s,v in cells[moved.get(m,k)]:
     t=tuple(sorted((project(d,z) for z in w),key=lambda e:e[::-1]))
     a,b=pairg(t[:2])
     if len(t)==3:
      if t not in cache:
       x=query[t[2]];cache[t]=x&~a,x&~b
      a,b=cache[t]
      a^=allbits;b^=allbits
     value=(v&a)^(v&b)
     assert previous.setdefault(s,value)==value
     for u in dest:
      terms+=1;values[project(d,u)]^=value
   terminal+=len(previous)
  main,count=stages(h)
  assert gates+terms-I==main-6*sum(saved(h)) and terminal==count
  assert len(cache)==product_count(h)
  return {e:values[e]^values[e[:1]]^values[e[1:]] for e in E}
 A=serve(Y);B=serve({e:Y[e]^T[e] for e in E})
 assert reduce(xor,((A[e]^B[e])&T[e] for e in E))==sum(1<<(i*(N+1)) for i in range(N))
 return N,N*N,R,I
def small_case_test():
 tests=[route_check(h,10,True) for h in (14,15,17)]
 assert tests[1]==route_check(15)
 return dict(passed=True,library=library(),algebra=algebra(),prefixes=prefix_audit(),decoder=tests,saved=check(11),replay=replay())
def library():
 # Complete restricted truth-table check for each kind of query gate.
 # Symbols 0,1 mean constants and 2 through 4 the free query bits.
 status=Counter()
 for arity in (2,3):
  mask=(1<<(1<<arity))-1
  words=[0,mask]+[sum(1<<i for i in range(1<<arity) if i>>j&1) for j in range(arity)]
  def wire(t,mix,op):
   a,b=words[t[0]],words[t[1]]
   v=a^b if op else a|b
   if len(t)==3:
    v=words[t[2]]&(mask^v)
    if mix:v^=mask
   return v
  free=tuple(range(2,2+arity))
  tests={wire(free,0,op):op for op in (0,1)}
  for length in range(1,6):
   for T in product(range(arity+2),repeat=length):
    if T.count(1)>5-arity or any(T.count(i)!=1 for i in free):continue
    m=reduce(and_,map(words.__getitem__,T))
    status["monomial_signs"]+=2
    assert m not in tests and mask^m not in tests
    for d in (2,3):
     u=length-d
     if u not in (0,2,3):continue
     t=T[:d];p=reduce(and_,map(words.__getitem__,T[d:]),mask)
     for op in (0,1):
      v=p&wire(t,u,op)
      for z in (v,v^mask):
       status["branch_signs"]+=1
       if z in tests:
        status["self_or_descendant"]+=1
        assert d>=arity and set(t[:2])=={2,3} and op==tests[z] and (arity==2 or t[2]==4),(arity,op,T,d,z,tests)
 return dict(status)
def geometry():
 # Direct enumeration for the public finite sums. This path builds no native instance.
 families=census()[1]
 levels2,third,deeper=levels()
 masks=set(census()[0])|set().union(*families)
 tails={tail(row,h) for row,r in schedule()[0].items() for h,a in r}
 def order(s):
  def pick(t):return sorted(t,key=lambda j:sum((i-j)%2==0 for i in t))
  p,u,v=pick(s[:3]);a,r,t=pick(s[4:7]);q,c,d=pick(s[7:])
  return q,a,s[3],p,u,v,d,r,t,c
 def direct(records,key):
  g=defaultdict(int)
  pos=[i for i in range(10) if not key>>i&1]
  for i,x in enumerate(records):g[tuple(x[l] for l in pos)]|=1<<i
  return set(g.values())
 def layout_test(records,h):
  N=Counter();G=defaultdict(dict)
  for z,partners in MODEL.pivots.items():
   by=defaultdict(list)
   for i,x in enumerate(records):by[x[:z]+(-1,)+x[z+1:]].append(x[z])
   for x,y in by.items():
    q,a,b,p,u,v,d,r,t,c=x
    fixed={3:(b,u,v,a,q),1:(b,min(q,c,d),r,t,c),0:(max(a,r,t),c,d,r,t),2:(max(p,u,v),min(a,r,t),r,t,c)}[z]
    shape=z,len(y)
    N[shape]+=1
    addr=tuple(sorted(y)),tuple(x[j] for j in partners)
    assert G[shape].setdefault(fixed,addr)==addr
  H0,C=shapes(h)
  assert N==C and Counter({k:len(v) for k,v in G.items()})==H0
 def fibres_test(records,h):
  C={key:direct(records,key) for key in masks}
  def count(f,L=None):return evaluate(polynomial(f,L),h)
  for key,r in C.items():assert count((key,))==len(r)
  for f in families:
   assert len(set.intersection(*(C[t] for t in f)))==count(f)
  for a,b in deeper:
   if len(levels2[a,b])==2:
    f=(a|b,levels2[a,b][1])
    r=C[f[0]]&C[f[1]]
    assert len(r)==count(f)
    inside=reduce(or_,r,0)
    assert sum(bool(x&inside) for x in C[a])==count(f,a)
 def shared(records,h):
  ground=set()
  I={i:[j for j in range(10) if i>>j&1] for i in range(1024) if i.bit_count()==2}
  for D in records:
   q={i:(1<<D[a])|(1<<D[b]) for i,(a,b) in I.items()}
   for t in tails:
    w=tuple(sorted(q[i] for i in t))
    ground.add(w);ground.add(w[:2])
  assert len(ground)==product_count(h)
  return len(ground)
 sizes=[];total=0
 for h in range(10,19):
  records=[order(s) for s in combinations(range(h),10)]
  total+=len(records)
  layout_test(records,h)
  check(h)
  if h<=14:
   fibres_test(records,h)
   sizes.append(shared(records,h))
 return dict(projection_types=len(masks),intersection_types=len(families),records=total,ground_tuples=sizes)

def quintic_witnesses(rows,moved):
 # Row IDs index sorted, canonical length-five tuples only, starting at 0.
 five=sorted(m for m in rows if len(m)==5)
 tags=[a for a in range(1024) if a.bit_count() in (1,2)]
 assert len(five)==38142
 all_ids={a:[] for a in tags}
 leaders={a:[] for a in tags}
 for j,m in enumerate(five):
  assert tuple(sorted(set(m)))==m and all(e.bit_count()==2 and 0<e<1024 for e in m)
  dest=[a for head,A in rows[m] for a in A]
  assert len(dest)==len(set(dest))
  for head,A in rows[m]:
   dropped=head[0]|head[1] if m in moved else head[-1]
   for a in A:
    assert not a&dropped
    all_ids[a].append(j)
    if len(dest)==1 or (a.bit_count()==1 and sum(t.bit_count()==1 for t in dest)==1):
     leaders[a].append(j)
 assert min(map(len,all_ids.values()))==504
 witnesses=[]
 local={}
 for a in tags:
  assert leaders[a] and len(set(all_ids[a]))==len(all_ids[a])>=2
  i=leaders[a][0]
  j=next(z for z in all_ids[a] if z!=i)
  assert i!=j and len(set(five[i])^set(five[j]))>=2
  witnesses.append([a,i,j])
  local[a]=[tuple(tuple(t for t in range(10) if e>>t&1) for e in five[z]) for z in (i,j)]
 # At every ground coordinate construct the least ten-set explicitly.
 # Images use injective integer labels for unordered pairs.
 count=0
 for width in (1,2):
  for key in combinations(range(H),width):
   D=tuple(sorted(key+tuple(x for x in range(10) if x not in key)[:10-width]))
   assert len(set(D))==10 and D[-1]<H
   r=roles(D)
   assert tuple(sorted(r))==D
   a=sum(1<<r.index(x) for x in key)
   assert tuple(sorted(r[t] for t in range(10) if a>>t&1))==key
   left,right=local[a]
   X={min(r[u],r[v])*H+max(r[u],r[v]) for u,v in left}
   Y={min(r[u],r[v])*H+max(r[u],r[v]) for u,v in right}
   # Different squarefree monomials on D. Each exclusive assignment
   # sets exactly one of their two edge sets to one.
   assert len(X)==len(Y)==5 and X-Y and Y-X
   count+=1
 assert count==H+comb(H,2)
 return dict(height=H,ground_checked=count,minimum_distinct=504,local_ids=witnesses)

def certificate():
 # Explicitly check all eligibility requirements of the final routing table.
 rows,moved=schedule()
 levels2,third,deeper=levels()
 repeats=Counter();shapes0=Counter()
 double=set()
 for p,drops in levels2.items():
  f,g=start(*p)
  assert f in MODEL.first and all(d&~(f|g)==0 for d in drops)
  if p in SHORT:
   assert len(drops)<=2
   prev=MODEL.first[f]
   for d in drops:
    assert prev&d==prev and prev!=d
    prev=d
   if f in MODEL.first and g in MODEL.first and (f&g) in (128,256,512) and p not in REVERSE:
    assert drops==(f|g,) and not g&MODEL.first[f] and not f&MODEL.first[g]
    double.add(p)
  else:
   assert not f&g and 1<=len(drops)<=2
   assert all(d&f==f and (d^f).bit_count()==1 and (d^f)&g for d in drops)
 assert double=={(2|v,1|v) for v in (128,256,512)}|{(1|v,4|v) for v in (128,256,512)}
 assert {start(*p)[0] for p in levels2 if p not in SHORT}==set(MODEL.first)
 for row,routes in rows.items():
  repeats[len(routes)]+=1
  if row in moved:
   assert len(routes)==1
   h=routes[0][0]
   assert len(h)==3 and h[:2]==moved[row] and h[:2] not in SHORT
   assert h[2]==levels2[h[:2]][0]
  for h,a in routes:
   assert len(h) in (3,5)
   assert h[0]!=h[1] and h[0] in row and h[1] in row
   if len(h)==5:
    assert h[3] in row and h[3] not in h[:2]
    assert (h[4]^h[2]).bit_count()==1 and h[4]&h[2]==h[2]
    assert h[3]&(h[4]^h[2]) and not h[3]&h[2]
   d=h[0]|h[1] if row in moved else h[-1]
   assert not d&reduce(or_,tail(row,h)+a)
   shapes0[str(len(row))+' factors / '+str(len(support(h)))+' early / '+str(d.bit_count())+' dropped']+=1
 # Small ground sets also check the multi-route fibre intersection formulas.
 return dict(passed=True,quintics=quintic_witnesses(rows,moved),branches=sorted(repeats.items()),routes=[shapes0[t] for t in sorted(shapes0)],heads=len(levels2),
  short=len(SHORT),third=len(third),extra=len(deeper),geometry=geometry())

@cache
def native_points():
 h=H;Q=comb(h,2)
 n=comb(h,10)
 assert n>=10**K
 L,Z=route_check(h)
 chunks=allocate(h,BLOCK,10**(K+3))
 S,R,I,P0=layout(h,BLOCK,chunks)
 main,terminal=stages(h)
 adapt=6*sum(saved(h))
 mix=product_count(h)
 GA=I+main-adapt+3*terminal+2*mix-Q-h+2*Q
 srv=dict(S=S,R=R,B=R,U=I,GP=P0,GA=GA,Cq=Q,Ca=Q)
 return [dict(params=dict(h=h,k=K,routing=L,reused=Z,main=main,terminal=terminal,adaptive=adapt,mix=mix),n0=n,servers=[srv,dict(srv)],GQ=L+2*Q,GR=3*Q-1,kc='perfect',kp='perfect')]
def nominations():return []
def details(k):
 x=native_points()[0];s=x['servers'][0]
 side=[str(s[t]) for t in 'S R B U GA GP Cq Ca'.split()]
 r=dict(S=s['S'],P=s['S']+s['GP'],W=BLOCK*s['R']+s['GA'],C=s['Cq']+s['Ca'],L=x['GQ']+x['GR'])
 p=dict(id='routed10-'+str(k),n0=str(x['n0']),s1=side,s2=side,gq=str(x['GQ']),gr=str(x['GR']),kc='p',kp='p')
 return p,{k:str(v) for k,v in r.items()}
if __name__=='__main__':
 arg=json.load(sys.stdin)
 assert arg['k']==K
 if arg['mode']=='certificate':print(json.dumps(certificate()))
 elif arg['mode']=='small_case_test':print(json.dumps(small_case_test()))
 else:
  assert arg['mode']=='size'
  p,scores=details(K)
  print(json.dumps(dict(mode='size',k=K,count=1,pts=[p],claimed_scores=scores)))
