# Fix log: "you're stupid" PDF to txt

~~~
Cause: font subset YZASSZ+Utsaah (CID TrueType) has a corrupted character map. Its glyphs render correctly in the PDF image, but extraction returns a shifted code: every lowercase a-z comes out as chr(code-6) ([ \ ] ^ _ ` a b ... t), and curly quotes come out as U+2015/2016/2017/2018.
Decode used: lowercase = chr(ord(x)+6); U+2016 -> right single quote; U+2017 -> left double quote; U+2018 -> right double quote; U+2015 -> left single quote.
Visual confirmation: glyph contact sheet of all 66 distinct extracted symbols from this font, cropped from rendered pages, read as an image; every mapping above matched. Checked again against rendered pages 9, 14, 48, 50, 60, 120-122, 127, 148, 188, 264, 265.
Independent check: all 283 pages rendered at 150 dpi and OCR'd; 192 pages match the text exactly, the rest differ only by OCR dropped lines, reordering or l/i/1 confusion (no text errors found).
Jumbled runs repaired: 2461 runs on 225 pages (listed below as page | before | after).
~~~

## Manual repairs (text not present as text in the PDF, transcribed from page images)

- p3: title block extracted as junk ("' ."); read from image: "You're STUPID." and "THE NEO-MACHIAVELLIAN".
- p6-7: Table of Contents is a picture (rail map); transcribed from image in page-number order.
- p9, 14, 21, 25, 39, 46, 57, 61, 73, 82, 88, 95, 108, 116, 126, 139, 152, 162, 179, 213, 218, 222, 232, 241, 248, 260, 274: chapter titles are grunge-font images in the margin; read from images, all match the Table of Contents. p188 title is text.
- p188: rotated sidebar text pulled apart into single letters; read as one title.
- p264, p265: two hand-drawn illustrations, marked with [Illustration: ...] notes.
- p48: U+2015 decoded to opening single quote (confirmed on image: 'the death tax').
- Line-end hyphens: 20 joins decided by dictionary (see below); second-hand kept hyphenated to match the book's other use.

## Per-run fixes

~~~
p9 | qb_nb_l sio‖l_ [q[l_ i` cn il hin | whether you’re aware of it or not
p9 | h^ sio | nd you
p9 | bcm \iie cm hin mo\ncnf_^ | his book is not subtitled
p9 | ‗ | “
p9 | iq ni | ow to
p9 | lao_ | rgue
p9 | iac][ffs | ogically
p9 | ‘ il ‗ | ” or “
p9 | iq ni | ow to
p9 | lao_ | rgue
p9 | [clfs | airly
p9 | ‘ \on ‗ | ” but “
p9 | iq ni | ow to
p9 | lao_ | rgue
p9 | ``_]ncp_fs | ffectively
p9 | ‘ | ”
p9 | b[n | hat
p9 | m qb[n lb_nilc] cm [ff [\ion | s what rhetoric is all about
p10 | bcm \iie‖m m_]ih^ ncnf_ cm | his book’s second title is
p10 | ^c]ncih[ls sio jli\[\fs ^ih‖n ][l_ ni ehiq | dictionary you probably don’t care to know
p10 | ch ][m_ | in case
p11 | sio ^i | you do
p11 | cn‖m nb_ | it’s the
p11 | r`il^ | xford
p11 | hafcmb | nglish
p11 | c | i
p11 | ‗ | “
p11 | b_ _gjfisg_hn i` ]ohhcha [h^ ^ojfc]cns ch mn[n_]l[`n il ch a_h_l[f ]ih^o]n | he employment of cunning and duplicity in statecraft or in general conduct
p11 | ‘ | ”
p11 | ohhcha [h^ | unning and
p11 | sio ^ih‖n ehiq sio om_ nb_g | you don’t know you use them
p11 | li[^_hcha | roadening
p11 | ff nb_ j[j_lm | ll the papers
p11 | ‖p_ | ’ve
p11 | jifcnc]m | politics
p11 | mj_]c`c][ffs | specifically
p11 | b[n‖m hin h_i | hat’s not neo
p11 | []bc[p_ffc[hcmg | achiavellianism
p11 | b[n‖m | hat’s
p11 | []bc[p_ffc[hcmg | achiavellianism
p11 | io | ou
p11 | nbche | think
p11 | ‖p_ ^ih_ nb[n q_ff b | ’ve done that well h
p11 | [mnfs | astly
p11 | nbcm \iie‖m jlij_l ncnf_ cm | this book’s proper title is
p11 | io‖l_ | ou’re
p11 | nojc^ | tupid
p12 | bcm cmh‖n \_][om_ sio‖l_ mnojc^ | his isn’t because you’re stupid
p12 | io‖l_ hin | ou’re not
p12 | on | ut
p12 | ‖g | ’m
p16 | ih_ j_lmih‖m ^_g[h^m [l_ m[ncm`c_^ | one person’s demands are satisfied
p16 | nb_ lb_nilc] q[m | the rhetoric was
p18 | ‗ | “
p18 | b_ moh cm nb_ ]ihncho_^ miol]_ i` [ff g[nn_l [h^ _h_las ih | he sun is the continued source of all matter and energy on
p18 | [lnb | arth
p18 | ‘ | ”
p18 | ‗ | “
p18 | [l[]e | arack
p18 | \[g[ cm nb_ | bama is the
p18 | hcn_^ | nited
p18 | n[n_m i` | tates of
p18 | g_lc][ | merica
p18 | ‘ | ”
p18 | ‗ | “
p18 | io [l_ l_[^cha nbcm m_hn_h]_ | ou are reading this sentence
p18 | ‘ | ”
p18 | ‗ | “
p18 | ehiq biq ni nc_ gs mbi_ | know how to tie my shoe
p18 | ‘ | ”
p19 | hilg[f | normal
p19 | \on nb_l_ | but there
p19 | m hi []no[f ‗hilg[f‘ b_l_ | s no actual “normal” here
p19 | b[n | hat
p19 | ][h‖n | can’t
p19 | \on [m sio | but as you
p19 | ff m__ | ll see
p19 | nbcm cm go]b gil_ ^c``c]ofn ni | this is much more difficult to
p20 | cp_m ‗nb_ jo | ives “the pu
p20 | ‘ [h^ b_ `ch[ffs acp_m ch | ” and he finally gives in
p20 | nbcm cm _``_]ncp_ | this is effective
p21 | ‖n l_g_g\_l siol n[fe `[pil[\fs | ’t remember your talk favorably
p21 | i | o
p21 | nb_ j_lmih sio‖l_ n[fecha ni [h^ siol [o^c_h]_ [h^ | the person you’re talking to and your audience and
p21 | j_lmo[^_ | persuade
p21 | [m cn‖m i`n | as it’s oft
p22 | c` nb[n [mmi]c[ncih q[mh‖n n[e_h [^p[hn[a_ i` | if that association wasn’t taken advantage of
p23 | bcm \iie cm hin mo\ncnf_^ | his book is not subtitled
p23 | ‗ | “
p23 | iq ni | ow to
p23 | m_ | se
p23 | b_nilc] | hetoric
p23 | ``_]ncp_fs | ffectively
p23 | ‘ \on ‗ | ” but “
p23 | iq ni | ow to
p23 | lao_ | rgue
p23 | ``_]ncp_fs | ffectively
p23 | ‘ | ”
p23 | mig_nbcha nb[n sio ^ih‖n \_fc_p_ | something that you don’t believe
p23 | io g[s q[hn ni | ou may want to
p25 | [h^ aliaacfs m[c^ | and groggily said
p25 | ‗ | “
p25 | ][h b_[l sio aosm | can hear you guys
p25 | g_ | me
p25 | ‘ | ”
p25 | _ chmcmn_^ nb[n q_ q_l_h | e insisted that we weren
p25 | n m[scha [hsnbcha | t saying anything
p26 | gs liigg[n_ m[c^ | my roommate said
p26 | ‗ | “
p26 | ]iof^ b_[l sio aosm n[fecha [\ion g_ | could hear you guys talking about me
p26 | ‘ mb_ g_[hn | ” she meant
p26 | ‗ | “
p26 | ]iof^ b_[l sio aosm n[fecha | could hear you guys talking
p26 | ‘ | ”
p26 | b[n cm | hat is
p26 | q_ qie_ b_l oj [a[ch | we woke her up again
p26 | _m | es
p26 | m__g_^ fce_ nb_ moj_l`foiom ‗[\ion g_‘ q[m nb_ | seemed like the superfluous “about me” was the
p26 | joljim_ i` \inb | purpose of both
p26 | ‗ | “
p26 | b_[l^ sio n[fecha | heard you talking
p26 | ‘ [h^ | ” and
p26 | ‗ | “
p26 | b_[l^ | heard
p26 | n[fecha [\ion g_ | talking about me
p26 | ‘ \on nb[n fcnnf_ ‗[\ion g_‘ | ” but that little “about me”
p26 | h^ qb[n i` ‗ | nd what of “
p26 | b_[l^ sio aosm n[fecha‘ | heard you guys talking”
p26 | iq | ow
p27 | chnli^o]_ pi][\of[ls | introduce vocabulary
p27 | _ | e
p27 | a | g
p27 | ‗ | “
p27 | i^ cm [ff | od is all
p27 | jiq_l`of‘ | powerful”
p27 | cm acpcha pi][\of[ls [\ion nb[n ]lcg_ | is giving vocabulary about that crime
p27 | ` | f
p27 | n_p_‖m ^_m]lcjncih ]ihnl[^c]nm | teve’s description contradicts
p27 | [ffs‖m | ally’s
p27 | b_ cm chnli^o]cha | he is introducing
p27 | qil^m | words
p27 | [ffs q[hnm nb_ qil^m ‗^c^ cn‘ ni ai h_rn ni l_`_l_h]_m i` | ally wants the words “did it” to go next to references of
p27 | n_p_ | teve
p27 | n_p_ q[hnm nb_ qil^m ‗^c^h | teve wants the words “didn
p27 | n ^i cn‘ ni ai h_rn ni l_`_l_h]_m ni bcg | t do it” to go next to references to him
p27 | b_s [la | hey arg
p29 | nb_ jbl[m_ | the phrase
p29 | ‗ | “
p29 | b_[l^ sio n[fecha | heard you talking
p29 | ‘ cm lcabn \_`il_ mig_ih_ _hn_lm [ ^cm]ommcih | ” is right before someone enters a discussion
p29 | ‗ | “
p29 | b_[l^ sio n[fecha | heard you talking
p29 | e | k
p29 | ][h b_fj | can help
p29 | ‘ | ”
p29 | nb_l ^_m]lcjncihm qile fce_ nbcm [m q_ff | ther descriptions work like this as well
p29 | ‗ | “
p29 | _mn_l^[s | esterday
p29 | [m | as
p29 | q[m mcnncha ih nb_ nicf_n | was sitting on the toilet
p29 | cn i]]oll_^ ni g_ | it occurred to me
p29 | ‘ ‗ | ” “
p29 | b_h | hen
p29 | q[m [ \is | was a boy
p29 | ‘ | ”
p29 | pi][\of[ls [h^ [ mj_[e_l | vocabulary and a speaker
p29 | ‗ | “
p29 | ^cncha q[m p_ls ^c``c]of | diting was very difficul
p29 | [fiha qcnb q_ff | along with well
p29 | ‘ | ”
p29 | n nb_ p_ls f_[mn | t the very least
p29 | [ff ^_m]lcjncihm | all descriptions
p29 | iq | ow
p29 | c` qcnb ‗ | if with “
p29 | b_[l^ sio a | heard you g
p29 | g_ | me
p29 | ‘ gs liigg[n_ q[m chnli^o]cha b_lm_f` chni nb_ ^cm]ommcih | ” my roommate was introducing herself into the discussion
p29 | q_ qiof^ _rj_]n b_l ni ]ihncho_ | we would expect her to continue
p29 | ‗ | “
p30 | nb_ ^_me ip_l nb_l_ | the desk over there
p30 | ‘ | ”
p30 | on nb[n ^c^h | ut that didn
p30 | n b[jj_h | t happen
p30 | b_ | he
p30 | ^_me | desk
p30 | mi ‗ | so “
p30 | b_[l^ sio aosm n[fecha‘ q[m nb_ g[ch | heard you guys talking” was the main
p30 | fcabc_lc‖m | lighieri’s
p30 | m[sm | says
p30 | ‗ | “
p30 | b_[l^ sio aosm n[fecha | heard you guys talking
p30 | ‘ | ”
p30 | b_ bchn cm nb[n nb_ | he hint is that the
p31 | [fl_[^s m[c^ qb_h nb_ nbcl^ j_lmih m[sm | already said when the third person says
p31 | ‗ | “
p31 | b_[l^ sio n[fecha | heard you talking
p31 | ‘ | ”
p31 | b_ bchn cm nb_l_ cm hi h__^ ni mogg[lct_ | he hint is there is no need to summarize
p31 | [h^ m[sm ni b_l ec^m | and says to her kids
p31 | ‗ | “
p31 | b_[l^ sio aosm n[fecha | heard you guys talking
p31 | ‘ | ”
p31 | b_ | he
p31 | m[c^ | said
p31 | ‗ | “
p31 | b_[l^ sio aosm n[fecha‘ | heard you guys talking”
p31 | b[n q[m nb_ bc | hat was the hi
p31 | qcnbion nb_ ‗[\ion g_‘ [n nb_ _h^ | without the “about me” at the end
p31 | ‗ | “
p31 | b_[l^ sio aosm n[fecha‘ cm [h chmnlo]ncih | heard you guys talking” is an instruction
p31 | _p_h nbioab cn | even though it
p31 | m [ ^_m]lcjncih | s a description
p31 | h^ ‗ | nd “
p31 | b_[l^ sio aosm n[fecha [\io | heard you guys talking abou
p31 | g_ | me
p31 | ‘ b[m _p_h gil_ jimmc\f_ chmnlo]ncihm ni cn | ” has even more possible instructions to it
p31 | \_][om_ nb_ ‗[\ion g_‘ ]iof^ \_ moj_l`foiom | because the “about me” could be superfluous
p31 | il hin | or not
p32 | ^c``_l_h]_ ch qb[n chmnlo]ncih cm b_[l^ | difference in what instruction is heard
p32 | igj[l_ ‗ | ompare “
p32 | _ ecff_^ gs `[nb_l | e killed my father
p32 | ‘ [h^ ‗ | ” and “
p32 | _ gol^_l_^ gs `[nb_l | e murdered my father
p32 | ‘ | ”
p32 | s ^c``_l_hn | y different
p32 | ‗ | “
p32 | _ ecff_^ gs `[nb_l‘ ^i_mh | e killed my father” doesn
p32 | n | t
p32 | qbi ‗ecff_^ gs `[nb_l‘ cm nb_ _r_]oncih_l | who “killed my father” is the executioner
p32 | _lb[jm | erhaps
p32 | ‗ | “
p32 | _ gol^_l_^ gs `[nb_l‘ ch nb_ ^c]ncih[ls | e murdered my father” in the dictionary
p32 | ‗ | “
p32 | _ gol^_l_^ gs `[nb_l‘ | e murdered my father”
p32 | b_ | he
p33 | ‗ | “
p33 | ilns | orty
p33 | `cp_ s_[lm i` b[l^ f[\il ecff_^ gs `[nb_l | five years of hard labor killed my father
p33 | ‘ | ”
p33 | ‗ | “
p33 | ilns | orty
p33 | `[nb_l | father
p33 | ‘ | ”
p33 | ‗ | “
p33 | _ ecff_^ gs c^_[ | e killed my idea
p33 | ‘ | ”
p33 | ‗ | “
p33 | _ gol^_l_^ gs c^_[ | e murdered my idea
p33 | ‘ | ”
p33 | ‗ | “
p33 | _l die_m ecff_^ nb_ ]liq^ | er jokes killed the crowd
p33 | ‘ | ”
p33 | ‗ | “
p33 | _l die_m gol^_l_^ nb_ ]liq^ | er jokes murdered the crowd
p33 | ‘ | ”
p34 | \_nq__h | between
p34 | ‗ | “
p34 | gg | mm
p34 | g[s\_ | maybe
p34 | s_[b | yeah
p34 | ‘ [h^ | ” and
p34 | ‗ | “
p34 | gg | mm
p34 | ie[s | okay
p34 | ‘ | ”
p34 | l_[]ncihm | reactions
p34 | ch nb[n | in that
p34 | fce_ | like
p34 | ‗ | “
p34 | gg | mm
p34 | ie[s | okay
p34 | ‘ [ fin gil_ nb[h | ” a lot more than
p34 | fce_ | like
p34 | ‗ | “
p34 | gg | mm
p34 | g[s\_ | maybe
p34 | s_[b | yeah
p34 | ‘ | ”
p34 | on | ut
p34 | ehiq nb[n | know that
p34 | ni | to
p34 | ch nb_ n_lg ‗m_lc[f ecff_l | in the term “serial killer
p34 | ‘ | ”
p34 | bs ^ih‖n q_ ][ff nb_g ‗m_lc[f gol^_l_lm | hy don’t we call them “serial murderers
p34 | ‘ mch]_ nb[n‖m qb[n nb_s [l_ | ” since that’s what they are
p34 | s | y
p34 | ecff_l | killer
p34 | _lb[jm c` q_ ][ff_^ nb_ ]lcgch[fm ‗m_lc[f gol^_l_lm | erhaps if we called the criminals “serial murderers
p34 | ‘ q_ qiof^h‖n `ch^ mo]b [ `[m]ch[ncih qcnb | ” we wouldn’t find such a fascination with
p34 | ^i_mh‖n mioh^ _rnl_g | doesn’t sound extrem
p35 | ‗ | “
p35 | _l die_m ecff_^ nb_ ]liq^ | er jokes killed the crowd
p35 | ‘ | ”
p35 | ‗ | “
p35 | b[n ]ig_^c[h | hat comedian
p35 | m lionch_ gol^_l_^ nb_ [o^c_h]_ | s routine murdered the audience
p35 | ‘ | ”
p35 | h_[lfs [ff nb_ qil^m ch \inb m_hn_h]_m | nearly all the words in both sentences
p35 | ‗ | “
p35 | b[ | ha
p35 | ]ig_^c[h‘ f_h^m [h [cl i` [onbilcns ni ‗b_l‘ nb[n | comedian” lends an air of authority to “her” that
p36 | nbcha | thing
p36 | i | o
p36 | ‗ | “
p36 | b[n ]ig_^c[h | hat comedian
p36 | m lionch_ | s routine
p36 | ‘ g_[hm nb_ m[g_ [m | ” means the same as
p36 | ‗ | “
p36 | _l die_m | er jokes
p36 | ‘ | ”
p36 | ‗ | “
p36 | b_ ]liq^‘ m__gm ^cmila[hct_^ | he crowd” seems disorganized
p36 | [fgimn ]ich]c^_hn[f | almost coincidental
p36 | ]igj[l_^ ni ‗nb_ [o^c_h]_ | compared to “the audience
p36 | ‘ | ”
p36 | b_l_ | here
p36 | m [fmi [ m_hm_ i` iqh_lmbcj ch ‗nb_ [o^c_h]_ | s also a sense of ownership in “the audience
p36 | ‘ fce_ cn | ” like it
p36 | m hin domn [ \oh]b | s not just a bunch
p36 | nbioabn i` jonncha ‗b_l [o^c_h]_‘ l[nb_l nb[h ‗nb_ [o^c_h]_‘ ni ]b[ha_ [ff nb_ qil^m ch nb_ m_hn_h]_ | thought of putting “her audience” rather than “the audience” to change all the words in the sentence
p36 | [fl_[^s cgjfc]cn ch ‗nb_ [o^c_h]_ | already implicit in “the audience
p36 | ‘ | ”
p36 | nbioabn cn q[m | thought it was
p36 | ni m__ nb_ iqh_lmbcj [fl_[^s cgjfc_^ ch ‗nb_ [o^c_h]_ | to see the ownership already implied in “the audience
p36 | ‘ | ”
p37 | ch a_h_l[f | in general
p37 | ‗ | “
p37 | b[n ]ig_^c[h | hat comedian
p37 | m lionch_ gol^_l_^ nb_ [o^c_h]_ | s routine murdered the audience
p37 | ‘ | ”
p37 | [ gon_^ ]igjimol_ nb[h b_[lcha | a muted composure than hearing
p37 | ‗ | “
p37 | _l die_m ecff_^ nb_ ]liq^ | er jokes killed the crowd
p37 | ‘ nb_ q[s | ” the way
p37 | qiof^ \lomb i`` mig_ih_ | would brush off someone
p37 | m oh_r]cn_^ [mm_mmg_hn i` [ gipc_ | s unexcited assessment of a movie
p37 | ‗ | “
p37 | iq q[m nb_ gipc_ | ow was the movie
p37 | ‘ | ”
p37 | ‗ | “
p37 | n q[m aii^ | t was good
p37 | fce_^ cn | liked it
p37 | ‘ | ”
p37 | lcabn qil^m | right words
p37 | l[nb_l nb[h nb_ qil^m h_[l\s | rather than the words nearby
p37 | [scha | aying
p37 | ‗ | “
p37 | ^cmjon_ nb[n | dispute that
p37 | ‘ cm b[lmb_l nb[h | ” is harsher than
p37 | ‗ | “
p37 | ko_mncih nb[n | question that
p37 | ‘ [h^ | ” and
p37 | qil^‖m nih_ cm gimn [^p[hn[a_iom | word’s tone is most advantageous
p37 | [scha | aying
p37 | ‗ | “
p37 | b_ cm | he is
p38 | qliha | wrong
p38 | ‘ cm ^c``_l_hn nb[h m[scha | ” is different than saying
p38 | ‗ | “
p38 | b_ cm hin lcabn | he is not right
p38 | ‘ | ”
p38 | ijjih_hn | opponent
p38 | on q_‖ff ^cm]omm m_g[hnc] ]bic]_ f[n_l | ut we’ll discuss semantic choice later
p40 | ‗ | “
p40 | ch_ | ine
p40 | qb[n_p_l | whatever
p40 | ‘ \on g[e_ mol_ nb_s ehiq sio mncff nbche cn‖m nb_cl `[ofn | ” but make sure they know you still think it’s their fault
p40 | pic^ fiiecha [n nb_g qbcf_ | void looking at them while
p40 | mig_nbcha fce_ | something like
p40 | ‗ | “
p40 | bs [l_ sio n[fecha ni g_ | hy are you talking to me
p41 | m[scha sio | saying you
p41 | l_ mills | re sorry
p41 | ‘ | ”
p41 | ` nb[n ^i_mh | f that doesn
p41 | n a_n nb_g ni | t get them to
p41 | ‗ | “
p41 | _ff | ell
p41 | g mills _p_h nbioab cn q[mh | m sorry even though it wasn
p41 | n gs `[ofn | t my fault
p41 | ‘ il | ” or
p41 | ‗ | “
p41 | g mills nb[n sio boln siolm_f` | m sorry that you hurt yourself
p41 | ‘ \_ mh[les | ” be snarky
p41 | [s | ay
p41 | ‗ | “
p41 | b | h
p41 | nb[n g[e_m cn [ff \_nn_l | that makes it all better
p41 | ‘ [h^ ]ihncho_ siol | ” and continue your
p42 | [h^ biq nb_s \_b[p_ ni do^a_ \s | and how they behave to judge by
p42 | mi cn‖m ihfs \s | so it’s only by
p43 | sio‖l_ [`n_l | you’re after
p43 | b_h siol `lc_h^ acp_m [h [onb_hnc] | hen your friend gives an authentic
p46 | nbioab | though
p46 | ‖ff al[hn nb[n b_ | ’ll grant that he
p46 | qbil_ | whore
p46 | ][h‖n \_ | can’t be
p46 | b_l_‖m hi ]iljil[n_ g[le_n `il g_ | here’s no corporate market for me
p46 | ` nb_l_ q[m | f there was
p46 | ‖^ jli\[\fs \_ [ ]iljil[n_ qbil_ | ’d probably be a corporate whore
p47 | b[n | hat
p47 | ile | ork
p47 | n‖m | t’s
p47 | in | ot
p47 | b[n | hat
p47 | io | ou
p47 | [s | ay
p47 | n‖m | t’s
p47 | b[n | hat
p47 | _ijf_ | eople
p47 | n‖m aii^ | t’s good
p47 | lcffc[hn \[mn[l^ | rilliant bastard
p47 | ohnt jiff_^ | untz polled
p47 | scha nb_ ‗\[^ aosm | ying the “bad guys
p47 | ‘ | ”
p47 | ijjih_hn _pcf | opponent evil
p47 | l[he | rank
p47 | ohnt‖m ch`ilg[ncih q[m jon ni | untz’s information was put to
p48 | bcgm_f` | himself
p48 | ‗ | “
p48 | ch]_ sio j[s nbcm n[r qb_h mig_ih_ ^c_m | ince you pay this tax when someone dies
p48 | ff_^ cn ―nb_ ^_[nb n[r‖ | lled it ‘the death tax’
p48 | ‘ | ”
p48 | iffcha mbiq_^ [h ip_lqb_fgcha hog\_l i` | olling showed an overwhelming number of
p48 | [ai nb_s ^c^h‖n gch^ nb_ _mn[n_ n[r | ago they didn’t mind the estate tax
p48 | [ffcha cn ‗nb_ ^_[nb n[r‘ g[^_ j_ijf_ nbche iol linn_h aip_lhg_hn | alling it “the death tax” made people think our rotten government
p48 | [\ion cn | about it
p48 | n q[m l_j_[n_^ [h^ _hal[ch_^ ch j_ijf_‖m | t was repeated and engrained in people’s
p48 | []e ch nb_ | ack in the
p48 | ‖m | ’s
p48 | [ g[h h[g_^ | a man named
p48 | a^_h | gden
p49 | koin_ | quote
p49 | ‗ | “
p49 | n cm [ | t is a
p49 | m]c_hnc`c] chmnlo]ncih | scientific instruction
p49 | `il chmn[h]_ | for instance
p49 | ‘ | ”
p49 | h^ f[n_l | nd later
p49 | ‗ | “
p49 | b_ | he
p49 | [fq[sm [h^ oh`fch]bchafs | always and unflinchingly
p49 | ‘ | ”
p49 | [mnf | astl
p49 | nl[n_ac] | trategic
p49 | _lpc]_m ionfch_^ | ervices outlined
p49 | cnf_l‖m n[]nc]m [m mo]b | itler’s tactics as such
p50 | ‗ | “
p50 | _p_l [ffiq nb_ jo\fc] ni ]iif i`` | ever allow the public to cool off
p50 | h_p_l [^gcn [ `[ofn | never admit a fault
p50 | j_ijf_ qcff miih_l il f[n_l \_fc_p_ cn | people will sooner or later believe it
p50 | ‘ | ”
p50 | ff nb_m_ b[p_ | ll these have
p50 | [l_ ][ff_^ ‗ | are called “
p50 | bioabn | hought
p50 | ifc]_ | olice
p50 | ‘ | ”
p50 | i mnl[s `lig | o stray from
p50 | cm [ ‗nbioabn ]lcg_ | is a “thought crime
p50 | ‘ | ”
p50 | il | or
p50 | _ila_ | eorge
p50 | lq_ff | rwell
p51 | jichnm ion nb[n nb_ n_lg ‗ | points out that the term “
p51 | lq_ffc[h‘ cm [mmi]c[n_^ qcnb | rwellian” is associated with
p51 | n‖m | t’s
p51 | ^i_mh‖n [ffiq ^io\f_ | doesn’t allow double
p51 | \_][om_ nb_ j_ijf_ ^c^h‖n | because the people didn’t
p51 | iig | oom
p51 | ^i_mh‖n b[p_ | doesn’t have
p51 | chmnih | inston
p51 | gcnb f_[lhcha | mith learning
p51 | ohnt \_gi[hm biq ‗ | untz bemoans how “
p51 | lq_ffc[h‘ ][g_ ni g_[h qb[n | rwellian” came to mean what
p52 | lq_ff | rwell
p52 | _ mbiof^ b[p_ mcgjfs jichn_^ ion | e should have simply pointed out
p52 | lq_ff‖m | rwell’s
p52 | ‖g hin ih_ ni ]ih`om_ a_hi]c^_ qcnb | ’m not one to confuse genocide with
p52 | j sio qch [laog_hnm | p you win arguments
p52 | [h^ nb[n‖m [m `[l [m | and that’s as far as
p52 | ‖ff _h]iol[a_ sio | ’ll encourage you
p52 | ‖ff b[p_ hi j[ln i` qb[n sio | ’ll have no part of what you
p52 | ch]fo^cha ‗m]c_hnc`c] chmnlo]ncih | including “scientific instruction
p52 | ‘ | ”
p52 | h [laog_hn | n argument
p53 | ^i_mh‖n b[p_ ni \_ nqi | doesn’t have to be two
p53 | n‖m hi fiha_l m__h [m ‗mjiies | t’s no longer seen as “spooky
p53 | ‘ | ”
p53 | b_l_ q[m [fmi jf_hns i` n_mncha ni ai [fiha qcnb cn | here was also plenty of testing to go along with it
p53 | \on cn‖m hin [ | but it’s not a
p53 | ehiqf_^a_ ni _hb[h]_ ]bcf^l_h‖m l_[^cha ]igjl_b_hmcih | knowledge to enhance children’s reading comprehension
p53 | n‖m [ mcgjf_ p_lmcih i` nb_ | t’s a simple version of the
p53 | l_[^ | read
p53 | b_ nif^ g_ | he told me
p53 | ‗ | “
p53 | _l_‖m [ qil^ `lig nb_ mnils q_‖l_ aicha ni l_[^ | ere’s a word from the story we’re going to read
p53 | ‘ | ”
p54 | ‗ | “
p54 | iq | ow
p54 | qb[n ^i sio nbche iol mnils cm aicha ni \_ [\ion | what do you think our story is going to be about
p54 | b[n ^i sio nbche qcff b[jj_h ch nb_ mnils | hat do you think will happen in the story
p54 | ‘ | ”
p54 | ‗ | “
p54 | iof^ cn \_ [\ion [hsnbcha _fm_ | ould it be about anything else
p54 | ‘ mb_ [me_^ | ” she asked
p54 | jf[s_l | player
p54 | l j_lb[jm cn‖m [\ion [ ec^ qbi []]c^_hnfs | r perhaps it’s about a kid who accidently
p54 | ‗ | “
p54 | iq qb[n ^i sio nbche nb_ mnils cm [\ion | ow what do you think the story is about
p54 | ‘ | ”
p55 | n_[g | team
p55 | ‗ | “
p55 | b[n q[m nb_ al_[n_mn jl[]nc]_ _p_l | hat was the greatest practice ever
p55 | ‘ | ”
p55 | ‗ | “
p55 | [mn ih_ | ast one
p55 | ‘ mb_ m[c^ | ” she said
p55 | [h^ joff_^ ion [ `iolnb | and pulled out a fourth
p55 | mcahc`c_m nb[n cn‖m | signifies that it’s
p56 | sio ch ]ihnlif i` qb_l_ nb_ [laog_hn qcff ai | you in control of where the argument will go
p56 | n‖m [ fin | t’s a lot
p56 | ]ihpch]_ j_ijf_ nb[n cn‖m nb_ lcabn qil^ | convince people that it’s the right word
p61 | g[nn_l biq cgjiln[hn j_ijf_ nbche sio [l_ | matter how important people think you are
p61 | sio‖l_ | you’re
p64 | n_ff b_l | tell her
p64 | ‗ | “
p64 | inbcha | othing
p64 | ‘ | ”
p64 | b[n | hat
p64 | m hin []no[ffs nlo_ | s not actually true
p64 | mncff | still
p64 | q_ | we
p64 | ^ ][ff q_[lcha hinbcha \on [ q_^^cha lcha ‗\_cha ]finb_^ | d call wearing nothing but a wedding ring “being clothed
p64 | ‘ | ”
p64 | on cn | ut it
p64 | m [fmi hin nb_ qbif_ nlonb | s also not the whole truth
p64 | [h^ ch | and in
p66 | io | ou
p66 | l_ l_[^cha [ \iie | re reading a book
p66 | on | ut
p66 | ‖g mol_ sio‖ff a_n lcabn ih nb[n [m miih [m sio‖l_ ^ih_ | ’m sure you’ll get right on that as soon as you’re done
p67 | ni [me | to ask
p67 | ‗ | “
p67 | iq go]b ^[g[a_ ^i ][lm ^i | ow much damage do cars do
p67 | [ go]b gil_ jijof[l b[\cn nb[h mgiecha | a much more popular habit than smoking
p67 | ‘ | ”
p67 | _ | e
p69 | qlin_ | wrote
p69 | ‗ | “
p69 | _ gomn hin `ila_n nb[n \s | e must not forget that by
p69 | _p_hno[ffs []]_jn bcm jichn i` pc_q | eventually accept his point of view
p69 | ‘ | ”
p69 | j[a_ | page
p71 | ni ^l[a nb_g ion i` sio | to drag them out of you
p71 | n[ln \s hin b[pcha ‗siol jimcncih | tart by not having “your position
p71 | ‘ | ”
p71 | ff sio h__^ ch il^_l ni [lao_ cm [ ]ihnl[ls | ll you need in order to argue is a contrary
p73 | ih qb[n nb_s nbche ‗_p_lsih_ _fm_‘ nbchem cm nlo_ | on what they think “everyone else” thinks is true
p73 | bcm [\mnl[]n hincih i` ‗_p_lsih_ _fm_‘ cm nb_ `of]log i` [ff [laog_hnm | his abstract notion of “everyone else” is the fulcrum of all arguments
p73 | n cm | t is
p73 | on nb_l_ cm hi []no[f ‗_p_lsih_ _fm_ | ut there is no actual “everyone else
p73 | ‘ cn | ” it
p73 | nblioab cn | through it
p73 | ‗ | “
p73 | p_lsih_ _fm_ cm ^icha cn | veryone else is doing it
p73 | ‘  ‗ | ”  “
p73 | p_lsih_ _fm_ m[sm mi | veryone else says so
p73 | ‘  ‗ | ”  “
p73 | p_lsih_ a_nm nbcm \on sio | veryone gets this but you
p73 | ‘ | ”
p73 | ‗_p_lsih_ _fm_ | “everyone else
p73 | ‘ _p_h qb_h q_ [l_ aicha [a[chmn nb_ | ” even when we are going against the
p73 | \_][om_ cn | because it
p73 | m hin ‗qb[n _p_lsih_ _fm_ cm [`n_l | s not “what everyone else is after
p73 | ‘ | ”
p73 | b_h ‗_p_lsih_ _fm_‘ cm nii ijjl_mmcp_ | hen “everyone else” is too oppressive
p73 | q_ []n ion [a[chmn nb_g | we act out against them
p73 | _ m[s | e say
p73 | ‗ | “
p73 | ^ih | don
p73 | n ][l_ qb[n _p_lsih_ _fm_ nbchem | t care what everyone else thinks
p73 | ‘ | ”
p74 | ‗_p_lsih_ _fm_‘ ch [ acp_h mcno[ncih | “everyone else” in a given situation
p74 | sio ][h g[hcjof[n_ nb_g \s [laocha nb[n ‗_p_lsih_ _fm_‘ | you can manipulate them by arguing that “everyone else”
p74 | [ff_ac[h]_m qcnb ‗_p_lsih_ _fm_‘ [m q_ff | allegiances with “everyone else” as well
p74 | io ][hhin | ou cannot
p74 | [ffc[h]_m qcnb ‗_p_lsih_ _fm_ | alliances with “everyone else
p74 | ‘ | ”
p74 | [hs f[hao[a_ mj_[e_l | any language speaker
p74 | p_h qb_h ‗_p_lsih_ _fm_‘ | ven when “everyone else”
p75 | ‗_p_lsih_ _fm_ | “everyone else
p75 | ‘ | ”
p75 | iq_p_l | owever
p75 | h_p_l [mmog_ nb[n cm nb_ | never assume that is the
p75 | ‗_p_lsih_ _fm_‘ [a[chmn sio | “everyone else” against you
p75 | iq ‗_p_lsih_ _fm_‘ cm pc_q_^ qcff ^_j_h^ [ | ow “everyone else” is viewed will depend a
p75 | [l_ [fih_ | are alone
p75 | _rjfc]cn chpi][ncih i` ‗_p_lsih_ _fm_‘ g[s | explicit invocation of “everyone else” may
p75 | i\pciom nb[n ‗_p_lsih_ _fm_‘ cm hin [lioh^ ni ]ih`clg qb[n nb_s nbche | obvious that “everyone else” is not around to confirm what they think
p75 | `n_h | ften
p75 | omcha ‗_p_ls\i^s _fm_‘ ch [ | using “everybody else” in a
p76 | ][ff ojih ‗_p_lsih_ _fm_‘ [m [h [onbilcns | call upon “everyone else” as an authority
p78 | \on _fcncmn | but elitist
p78 | nbchecha sio | thinking you
p78 | l_ \_nn_l nb[h ‗_p_lsih_ _fm_ | re better than “everyone else
p78 | ‘ | ”
p78 | jo\fc] _s_ | public eye
p78 | ‗_p_lsih_ _fm_‘ | “everyone else”
p78 | jf[sm [h cgjiln[hn lif_ | plays an important role
p79 | `n_l [ff | fter all
p79 | qb[n qiof^ ‗_p_lsih_ _fm_‘ nbche c` nb_ | what would “everyone else” think if the
p79 | i` ‗_p_lsih_ _fm_ | of “everyone else
p79 | ‘ | ”
p80 | nb_l_ [l_ [ `_q j_ijf_ nb[n jl[cm_ cn | there are a few people that praise it
p80 | ‗ | “
p80 | p_lsih_ b[n_m cn | veryone hates it
p80 | ‘ nb_ ]l_[nil nbchem | ” the creator thinks
p81 | cn‖m [ g[hs | it’s a many
p81 | ‗_p_lsih_ _fm_ | “everyone else
p81 | ‘ _p_h nbioab nb[n ^i_m hin | ” even though that does not
p85 | [l_h | aren
p85 | n ]ih`om_^ [m ni qbs sio‖l_ fcmn_hcha | t confused as to why you’re listening
p85 | n | t
p85 | m [ | s a
p89 | io‖l_ \inb g[echa siol jic | ou’re both making your poi
p89 | _ila_ | eorge
p89 | [lfch | arlin
p89 | m ‗ | s “
p89 | b_ | he
p89 | f[h_n cm | lanet is
p89 | ch_‘ | ine”
p89 | ig_ j_ijf_ | ome people
p90 | _s_m | eyes
p90 | __ gs _s_m | ee my eyes
p90 | b_s | hey
p90 | l_ m[scha | re saying
p90 | ‗ | “
p90 | c[l | iar
p90 | ‘ [ff | ” all
p91 | [ls | ary
p91 | ijjchm m[c^ | oppins said
p91 | ‗ | “
p91 | g_^c]ch_ `off i` moa[l b_fjm | medicine full of sugar helps
p91 | i ^iqh‘ | o down”
p91 | ig_nbcha fce_ nb[n | omething like that
p91 | ^c``_l_hn m_hm_ nb[h q_ q_l_ _rj_]ncha | different sense than we were expecting
p91 | ‗ | “
p91 | qi aosm q[fe chni [ \[l | wo guys walk into a bar
p91 | ‘ | ”
p91 | b_ m_noj | he setup
p91 | _ | e
p91 | p_ b_[l^ die_m | ve heard jokes
p92 | joh]b fch_ | punch line
p92 | ‗ | “
p92 | b_ nbcl^ ih_ ^o]em | he third one ducks
p92 | ‘ | ”
p92 | n | t
p92 | m hin hihm_hm_ | s not nonsense
p93 | o domn mn[ln_^ | u just started
p93 | [h^ cn‖m | and it’s
p96 | siol ]igjon_l ^i qb[n ^i_m \s m[scha | your computer do what does by saying
p96 | ‗ | “
p96 | h_ | ne
p96 | ‘ il | ” or
p96 | ‗ | “
p96 | _li | ero
p96 | ‘ chmn_[^ i` b[pcha nb_ \ch[ls ]i^_^ chni cn | ” instead of having the binary coded into it
p97 | ‗ | “
p97 | ol h_cab\ilm ][g_ ni n[fe ni g_ ni^[s | ur neighbors came to talk to me today
p97 | ‘ | ”
p97 | ‗ | “
p97 | b s_[b | h yeah
p97 | b[n | hat
p97 | ^ nb_s m[s | d they say
p97 | ‘ | ”
p97 | ‗ | “
p97 | b_s m[c^ s | hey said y
p97 | `lihn i` nb_ qch^iqm | front of the windows
p97 | ‘ | ”
p97 | [ mogg[ls | a summary
p97 | b_l_ cm hi | here is no
p97 | ‗ | “
p97 | _ffi | ello
p97 | ‘ qbc]b q[m jli\[\fs | ” which was probably
p98 | ^_n[cfm | details
p98 | [h^ q_ ^ih‖n l_n[ch ^_n[cfm qb_h q_ n[fe | and we don’t retain details when we talk
p99 | cn | it
p99 | m omo[ffs ch hc]_ | s usually in nice
p99 | lioh^_^ hog\_lm fce_ ‗ih_ | rounded numbers like “one
p99 | nbiom[h^‘ il ‗ | thousand” or “
p99 | \cffcih | billion
p99 | ‘ | ”
p99 | iol ijjih_hn qcff jli\[\fs | our opponent will probably
p100 | ‗ | “
p100 | b_ ^chim[olm ^c_^ | he dinosaurs died
p100 | gcffcih s_[lm [ai | million years ago
p100 | ‘ | ”
p100 | ‗ | “
p100 | _m | es
p100 | i^[s g[lem nb_ | oday marks the
p100 | gcffcihnb [hhcp_lm[ls | millionth anniversary
p100 | ‘ | ”
p100 | ni nb_ ch]l_^c\fs p[mn a_h_l[fct[ncih ‗ | to the incredibly vast generalization “
p100 | gcffcih s_[lm‘ | million years”
p107 | m[scha | saying
p107 | ‗ | “
p107 | b_[l | hear
p107 | sio | you
p107 | ‘ nb_m_ ^[sm | ” these days
p107 | i hi | o no
p107 | nb_l_ cm hi jlij_l q[s ni | there is no proper way to
p108 | ‗ | “
p108 | io ][h‖n | ou can’t
p108 | ‘ | ”
p109 | q[m | was
p109 | ‗ | “
p109 | m]b_q moljfom[a_ | schew surplusage
p109 | ‘ qbc]b cm nb_ mbiln_mn q[s ni m[s ch | ” which is the shortest way to say in
p109 | hafcmb | nglish
p109 | ‗ | “
p109 | _n lc^ i` _rnl[ qil^m | et rid of extra words
p109 | ‘ | ”
p109 | h^ [m | nd as
p110 | fce_fs cn cm ni \_ l_j_[n_^ | likely it is to be repeated
p110 | ‗ | “
p110 | _n lc^ i` _rnl[ qil^m | et rid of extra words
p110 | ‘ | ”
p110 | g[n]b nb_ msff[\f_ ]iohn i` ‗_m]b_q moljfom[a_ | match the syllable count of “eschew surplusage
p110 | ‘ fce_ | ” like
p110 | ‗ | “
p110 | _[p_ i`` _rnl[ qil^m | eave off extra words
p110 | ‘ il | ” or
p110 | ‗ | “
p110 | _f_n_ _rnl[ qil^m | elete extra words
p110 | ‘ | ”
p110 | m | s
p110 | \on ‗f_[p_ i``‘ gcabn hin o\ckocniomfs g_[h ‗a_n lc^ i` | but “leave off” might not ubiquitously mean “get rid of
p110 | ‘ [h^ | ” and
p110 | ijncihm ch `[pil i` ‗ | options in favor of “
p110 | _n lc^ i` _rnl[ qil^m | et rid of extra words
p110 | ‘ | ”
p111 | i` qb[n q[m ][ff_^ ‗mb_ff mbi]e‘ | of what was called “shell shock”
p111 | [l | ar
p111 | ni qb[n q[m ][ff_^ ‗jimn | to what was called “post
p111 | ^cmil^_l‘ \s | disorder” by
p111 | h^ nblioab nb_ bcmnils i` qb[n | nd through the history of what
p112 | ]f_[lfs q[hn_^ ni m[s | clearly wanted to say
p112 | ‗ | “
p112 | i | o
p112 | ‘ \on `il mig_ | ” but for some
p112 | qil^ m_hn_h]_ ][g_ ion | word sentence came out
p112 | ‗ | “
p112 | io ehiq | ou know
p112 | cn | it
p112 | m mi | s so
p112 | di\m | jobs
p112 | ‘ | ”
p112 | _lb[jm nbcm q[m b_l [nn_gjn ni \lcha oj [ | erhaps this was her attempt to bring up a
p113 | [fn_lh[ncp_ i` ‗ | alternative of “
p113 | _n lc^ i` _rnl[ qil^m | et rid of extra words
p113 | ‘ `[cfm | ” fails
p113 | ‗a_n lc^ i` _rnl[ qil^m‘ l_[ffs ihfs g_[hm qil^m | “get rid of extra words” really only means words
p113 | [h^ | and
p114 | m | s
p114 | ‗ | “
p114 | m]b_q moljfom[a_‘ | schew surplusage”
p114 | ihn_rn qcff jf[s cnm | ontext will play its
p114 | msff[\f_m | syllables
p114 | [h^ joh]no[ncih | and punctuation
p114 | il mj_]c`s nb[n b_ ^c^h‖n | or specify that he didn’t
p114 | ‗ | “
p114 | m]b_q moljfom[a_‘ q[m hog\_l `ioln__h i` | schew surplusage” was number fourteen of
p114 | ch ‗a_n lc^ i` _rnl[ qil^m | in “get rid of extra words
p114 | ‘ | ”
p119 | [h^ nb[n cm | and that is
p119 | qb_h sio _g\l[]_ ih_ | when you embrace one
p119 | sio‖l_ ihfs _p_l b[f` qliha | you’re only ever half wrong
p119 | b[n‖m [ `ohhs nbcha ni m[s | hat’s a funny thing to say
p119 | \on cn‖m [fmi | but it’s also
p119 | ]ihnl[^c]ncih | contradiction
p119 | c` sio q[hn | if you want
p119 | ‖g nbchecha mj_]c`c][ffs i` | ’m thinking specifically of
p120 | n[e_ mig_ chcnc[ncp_ | take some initiative
p120 | io‖l_ mojjim_^ ni \_ l_[]ncha | ou’re supposed to be reacting
p120 | [h^ cn‖ff ]_ln[chfs b[jj_h [m sio \_ach _rjfilcha qb[n nb_s ]ihnlc\on_ ni [h [laog_hn | and it’ll certainly happen as you begin exploring what they contribute to an argument
p120 | ih‖n \_ ^cm]iol[a_^ | on’t be discouraged
p120 | clmn | irst
p120 | nb_l_‖m hi f[q [a[chmn omcha | there’s no law against using
p121 | _‖m q[s ni nls ni a_n sio ni mo\gcn ni ]ihp_hncihm i` [laog_hn | e’s way to try to get you to submit to conventions of argument
p121 | ‖ff \_n gimn i` nb_ j_ijf_ qih‖n \_ [\f_ ni [hmq_l nbcm ko_mncih | ’ll bet most of the people won’t be able to answer this question
p121 | ‗ | “
p121 | i qb[n | o what
p121 | ‘ | ”
p121 | b_s gcabn m[s | hey might say
p121 | ‗ | “
p121 | n g_[hm sio‖l_ qliha | t means you’re wrong
p121 | ‘ | ”
p121 | io ][h | ou can
p121 | cihm cm nb[n nb_s l_fs ih ‗]iggih m_hm_ | ions is that they rely on “common sense
p121 | ‘ | ”
p121 | ‗ | “
p121 | ihnl[^c]ncihm h_a[n_ nb_gm_fp_m | ontradictions negate themselves
p121 | ‘ | ”
p121 | ‗ | “
p121 | b_s [fmi mojjiln nb_gm_fp_m | hey also support themselves
p121 | ‘ | ”
p121 | ‗ | “
p121 | on nb_s g[e_ siol jichn jichnf_mm | ut they make your point pointless
p121 | ‘ | ”
p121 | ‗ | “
p121 | i qb[n | o what
p121 | ‘ | ”
p121 | ‗ | “
p121 | i qbs mbiof^ | o why should
p121 | fcmn_h ni sio [n [ff | listen to you at all
p121 | ‘ | ”
p121 | ‗ | “
p121 | b[n‖m [ aii^ ko_mncih | hat’s a good question
p121 | \on sio ^_]c^_^ ni | but you decided to
p121 | sio‖p_ ]b[ha_^ hiq nb[n sio nbche | you’ve changed now that you think
p121 | ‖g hin qilnb | ’m not worth
p122 | fcmn_h ni sio | listen to you
p122 | io‖l_ domn aicha ni ]b[ha_ siol gch^ qb_h_p_l nbcham ^ih‖n ai siol q[s | ou’re just going to change your mind whenever things don’t go your way
p122 | ‘ | ”
p122 | ‗ | “
p122 | io mbiof^ fcmn_h \_][om_ | ou should listen because
p122 | ^ih‖n om_ ]ihnl[^c]ncihm | don’t use contradictions
p122 | ‘ | ”
p122 | ‗ | “
p122 | ‖^ fce_ ni \_fc_p_ sio | ’d like to believe you
p122 | \on sio | but you
p122 | siol gch^ | your mind
p122 | [h^ nb_h | and then
p122 | ‖^ \_ nb_ ihfs ih_ nb[n [al__m qcnb sio | ’d be the only one that agrees with you
p122 | mch]_ sio qiof^h‖n _p_h [al__ qcnb siolm_f` | since you wouldn’t even agree with yourself
p122 | lihc] | ronic
p122 | cmh‖n cn | isn’t it
p122 | nb[n sio‖^ \_ ]ihnl[^c]nils | that you’d be contradictory
p122 | on | ut
p122 | mojjim_ [n f_[mn nb_h sio‖ff \_ ]ihmcmn_hn | suppose at least then you’ll be consistent
p122 | cm | is
p122 | ‘ | ”
p122 | ‗ | “
p122 | on | ut
p122 | ^c^h‖n ]b[ha_ gs gch^ | didn’t change my mind
p122 | ‘ | ”
p122 | ‗ | “
p122 | b | h
p122 | nb_h sio‖ff b[p_ g_ `il [h [laog_hn | then you’ll have me for an argument
p122 | ]ihnl[^c]ncihm [h^ [ff | contradictions and all
p122 | ii^ | ood
p122 | ‘ | ”
p122 | ‗ | “
p122 | i | o
p122 | qih‖n | won’t
p122 | ihnl[^c]ncihm g[e_ hi m_hm_ | ontradictions make no sense
p122 | ‘ | ”
p122 | ‗ | “
p122 | iq mi | ow so
p122 | ‘ | ”
p122 | ‗ | “
p122 | iie [n nb_g | ook at them
p122 | ‘ | ”
p122 | ‗ | “
p122 | b[n [\ion nb_g | hat about them
p122 | ‘ | ”
p123 | ‗ | “
p123 | _ff | ell
p123 | domn fiie | just look
p123 | ‘ | ”
p123 | [jj_[f ni [h [l_[ i` ]iggih m_hm_ nb[n‖m mi ]iggih | appeal to an area of common sense that’s so common
p123 | q_ ^ih‖n _p_h b[p_ f[hao[a_ ni [^^l_mm cn | we don’t even have language to address it
p123 | cn | it
p123 | cn qcff m__g ni nb_g nb[n siol ijjih_hn ^i_mh‖n ehiq qb[n nb_s‖l_ n[fecha [\ion | it will seem to them that your opponent doesn’t know what they’re talking about
p123 | nbcham nb[h sio | things than you
p123 | [h^ sio qih‖n \_ [\f_ ni g[e_ siol | and you won’t be able to make your
p124 | _ omo[ffs ^i nbcm qb_h q_ ][h‖n `ch^ nb_ lcabn qil^ | e usually do this when we can’t find the right word
p124 | ‗ | “
p124 | b[n‖m nb[n qil^ | hat’s that word
p124 | ‖g fiiecha `il | ’m looking for
p124 | n‖m fce_ [h _r[gjf_ | t’s like an example
p124 | \on cn‖m hin | but it’s not
p124 | ‘ | ”
p124 | b[n‖m [ ]ihnl[^c]ncih nb[n | hat’s a contradiction that
p124 | q_ [l_ nlscha ni `ch^ [ qil^ | we are trying to find a word
p124 | \on qb_h nb_l_ mncff cmh‖n [gjf_ f[hao[a_ | but when there still isn’t ample language
p124 | [h^ q_ ^ih‖n gch^ nb[n | and we don’t mind that
p124 | ‗ | “
p124 | _nncha nbcm di\ q[m nb_ [\mifon_ \_mn nbcha nb[n‖m _p_l b[jj_h_^ ni g_ | etting this job was the absolute best thing that’s ever happened to me
p124 | n‖m [fmi nb_ [\mifon_ qilmn nbcha nb[n‖m b[jj_h_^ ni g_ | t’s also the absolute worst thing that’s happened to me
p124 | ‘ | ”
p124 | b_l_‖m hinbcha ]ih`omcha | here’s nothing confusing
p124 | [l_ hi aii^ qil^m | are no good words
p124 | iq | ow
p124 | mch]_ sio‖l_ [fl_[^s ch [ | since you’re already in a
p124 | ih‖n \_ mnojc^ | on’t be stupid
p124 | \on jf[s | but play
p125 | ^ih‖n h__^ ni f_n nb_g ao_mm lcabn | don’t need to let them guess right
p125 | l nb_s g[s [me | r they may ask
p125 | sio ^ih‖n b[p_ ni | you don’t have to
p125 | _ff nb_g | ell them
p125 | ‗ | “
p125 | [s\_ | aybe
p125 | ^c^h‖n g[e_ nbcm ]f_[l _hioab nqi | didn’t make this clear enough two
p125 | ‖g [`n_l | ’m after
p125 | ‘ | ”
p125 | bcm hin ihfs p[fc^[n_m siol ]ihnl[^c]ncih | his not only validates your contradiction
p126 | nlomn nb_g ni ehiq qb[n nb_s‖l_ n[fecha [\ion | trust them to know what they’re talking about
p126 | [m `[l | as far
p127 | mig_ih_ | someone
p127 | nb[n ^i_mh‖n g_[h q_‖ff h_]_mm[lcf | that doesn’t mean we’ll necessaril
p127 | _nncha nb[n [onbilcns qb_h sio ^ih‖n b[p_ cn cm | etting that authority when you don’t have it is
p128 | [ff_ac[h]_m \_][om_ nb_s ^ih‖n q[hn ni \_ il fiie | allegiances because they don’t want to be or look
p128 | nb_ ch`ilg[ncih nb_s‖l_ omcha | the information they’re using
p128 | mch]_ nb_s‖l_ omo[ffs hin [lioh^ | since they’re usually not around
p128 | sio h__^ ni jlip_ | you need to prove
p129 | qcnb siol [o^c_h]_ | with your audience
p129 | i b_l_‖m biq ni ^i nb[n | o here’s how to do that
p129 | io ]iof^ m[s | ou could say
p129 | ‗ | “
p129 | s `lc_h^ | y friend
p129 | i_ m[c^ cn‖m aicha ni l[ch nigilliq | oe said it’s going to rain tomorrow
p129 | ‘ | ”
p129 | iq sio ^ih‖n \_[ | ow you don’t bea
p129 | h_[l\s | nearby
p129 | on nbcm qih‖n [fq[sm qile | ut this won’t always work
p129 | b_ q_[nb_l cmh‖n mig_nbcha nb[n j_ijf_ [lao_ nii i`n_h | he weather isn’t something that people argue too often
p129 | [h^ ^i_mh‖n bif^ [ ^_[l jf[]_ ch g[hs j_ijf_‖m b_[lnm | and doesn’t hold a dear place in many people’s hearts
p129 | n_h^ ni [lao_ nbcham q_‖l_ [ fcnnf_ \cn j[mmcih[n_ | tend to argue things we’re a little bit passionate
p129 | ^_[l_l nb[h cn q[m | dearer than it was
p129 | ‗ | “
p129 | s `lc_h^ | y friend
p129 | i_ m[sm nb[n | oe says that
p129 | _qm | ews
p129 | [m | as
p129 | \l[b[g ^c^ qcnb | braham did with
p129 | m[[] | saac
p129 | ‘ | ”
p129 | bcm cmh‖n mig_nbcha | his isn’t something
p130 | j_lmih | person
p130 | ‗ | “
p130 | s `lc_h^ | y friend
p130 | i_ | oe
p130 | \l[b[g ^c^ qcnb | braham did with
p130 | m[[] | saac
p130 | ‘ | ”
p130 | bcm nii gcabn \_ [h ionlcabn fc_ | his too might be an outright lie
p130 | h_p_lnb_f_mm q_‖p_ l_[]b_ | nevertheless we’ve reache
p130 | qb_l_ | where
p130 | qbcf_ iol ijjih_hn gcabn ^cm[al__ | while our opponent might disagree
p130 | nb_s ][h‖n | they can’t
p131 | [me ni m__ nb_ j[j_l | ask to see the paper
p131 | ` sio ][h‖n mbiq nb_g qb_l_ | f you can’t show them where
p131 | i_ \_][om_ nb_ j[j_l ^i_mh‖n [jj_[l ni _rcmn | oe because the paper doesn’t appear to exist
p131 | qb_h | when
p131 | ijjih_hn‖m h_rn mn_j cm ni ^cm]l_^cn nb_ | opponent’s next step is to discredit the
p131 | _qcmb | ewish
p131 | ch ko_mncih | in question
p131 | b[n ^i_mh‖n _h^ domn \_][om_ sio | hat doesn’t end just because you
p131 | ^_j_h^_^ ih | depended on
p131 | i_ `il nb_ [lnc]f_ | oe for the article
p131 | sio ][h [^gcn cn‖m | you can admit it’s
p132 | nlomnqilnbch_mm [m mig_ih_ qbi ^i_mh‖n chmcmn nb_s‖l_ lcabn qb_h _p_ls\i^s b[m [h _r]_ff_hn | trustworthiness as someone who doesn’t insist they’re right when everybody has an excellent
p132 | gil_ [onbilcnc_m | more authorities
p132 | il ^cm]l_^cn siol ijjih_hn‖m | or discredit your opponent’s
p133 | c` cn‖m \_][om_ nb_s ^ih‖n q[hn ni loh nb_ lcme i` fiiecha mnojc^ \_][om_ nb_s ]iof^h‖n e__j oj | if it’s because they don’t want to run the risk of looking stupid because they couldn’t keep up
p133 | ai `il | go for
p133 | b_ m_]ih^ q[s ni jlip_ siol [onbilcns‖m qilnb cm nblioab cnm [mmi]c[ncihm | he second way to prove your authority’s worth is through its associations
p133 | ojjim_ q_ m[c^ | uppose we said
p133 | ‗ | “
p133 | s | y
p134 | m[]lc`c]_m | sacrifices
p134 | domn [m | just as
p134 | \l[b[g i``_l_^ oj | braham offered up
p134 | m[[] | saac
p134 | ‘ | ”
p134 | b_ m]_h[lci qiof^ jf[s ion nb_ m[g_ | he scenario would play out the same
p134 | \on cn‖m ]_ln[chfs [ | but it’s certainly a
p134 | c]b[l^ | ichard
p134 | [qechm cm []no[ffs [ m]c_hncmn | awkins is actually a scientist
p134 | nb_s‖l_ | they’re
p134 | fche | link
p134 | i_ ni gs ijjih_hn‖m `lc_h^ | oe to my opponent’s friend
p134 | cff | ill
p134 | nb_h cn‖m b[l^_l | then it’s harder
p135 | ]l_^c\cfcns `il | credibility for
p135 | cff [m q_ a[ch_^ `il | ill as we gained for
p135 | i_ | oe
p135 | b[n‖m nb_ | hat’s the
p135 | ^i_mh‖n domn ^iqhjf[s qb[n siol ijjih_hn m[sm | doesn’t just downplay what your opponent says
p135 | \on _f_p[n_m nb_ l_[ffs \[^ nbcha | but elevates the really bad thing
p135 | il _r[gjf_ | or example
p135 | nb_l_‖m [ | there’s a
p135 | mig_nbcha nb_s b[p_ ch ]iggih | something they have in common
p135 | on nb_s ^ih‖n | ut they don’t
p135 | nb[n | that
p135 | cnf_l‖m ^__^m gomn \_ n[e_h mi fcabnfs ch il^_l ni | itler’s deeds must be taken so lightly in order to
p136 | n[]nc] gimnfs l_m_lp_^ `il qb_h sio‖l_ fimcha nb_ [laog_hn | tactic mostly reserved for when you’re losing the argument
p136 | il qb_h siol [onbilcnc_m [l_h‖n nlomn_^ [m | or when your authorities aren’t trusted as
p136 | hn‖m | nt’s
p136 | h^ c` sio ][n]b siol | nd if you catch your
p136 | onbilcns cmh‖n l_m_lp_^ `il j_ijf_ | uthority isn’t reserved for people
p136 | ‖p_ \__h | ’ve been
p137 | nbioab cn q[mh‖n fiha [ai nb[n \_cha | though it wasn’t long ago that being
p138 | b_ f[mn nbcha | he last thing
p138 | ‖^ fce_ ni ]igg_hn ih cm [jj_[fm ni [onbilcns [m ‗`[ff[]c_m | ’d like to comment on is appeals to authority as “fallacies
p138 | ‘ | ”
p138 | ^ih‖n \_fc_p_ ch `[ff[]c_m | don’t believe in fallacies
p138 | [h^ nbcm ‗`[ff[]s‘ cmh‖n [h _r]_jncih | and this “fallacy” isn’t an exception
p138 | _ijf_ [jj_[f ni [onbilcns [ff nb_ ncg_ | eople appeal to authority all the time
p138 | b[n nb_s‖l_ ]igjf[chcha | hat they’re complaining
p138 | jf_[m_ ^i | please do
p138 | \_][om_ sio‖p_ \__h | because you’ve been
p139 | \_][om_ nb_s [l_h‖n \lioabn oj ch hilg[f | because they aren’t brought up in normal
p139 | _p_ls^[s | everyday
p139 | [hs jimmc\f_ _r]_jncih | any possible exception
p139 | _l_‖m [ mcgjf_ _r[gjf_ | ere’s a simple example
p140 | a_h_l[ffs nbche h_a[ncp_fs | generally think negatively
p140 | sio‖ff `ch^ siolm_f` ch | you’ll find yourself in
p140 | nbche jimcncp_fs | think positively
p140 | sio‖ff `ch^ siolm_f` ch a_h_l[ffs | you’ll find yourself in generally
p140 | slh_ _rjfc]cnfs mn[n_m nb[n cn cmh‖n domn a_h_l[ffs ]b[hacha siol ]cl]ogmn[h]_m | yrne explicitly states that it isn’t just generally changing your circumstances
p140 | [h^ cn‖m hin | and it’s not
p140 | ‗ | “
p140 | q[hn ni b[p_ [ ^[s i`` | want to have a day off
p140 | ‘  ‗ | ”  “
p140 | ‖^ fce_ gil_ gih_s | ’d like more money
p140 | ‘  ‗ | ”  “
p140 | ‖^ fip_ ni n[j nb[n [mm | ’d love to tap that ass
p140 | ‘ | ”
p140 | h^ mi ih | nd so on
p140 | b_ ]its nbcha | he cozy thing
p140 | qcff m[s | will say
p140 | ‗ | “
p140 | io m__ | ou see
p140 | b[n j_lmih qcmb_^ b[l^ | hat person wished hard
p141 | _hioab `il gih_s nb[n nb_s ain cn | enough for money that they got it
p141 | ‘ | ”
p141 | h^ c` mig_ih_ b[mh‖n ainn_h gil_ gih_s | nd if someone hasn’t gotten more money
p141 | nb_s m[s | they say
p141 | ‗ | “
p141 | io m__ | ou see
p141 | b[n | hat
p141 | \_nn_l | better
p141 | ‘ | ”
p141 | h^ qb_h cn ]ig_m ni nb_ ionl[a_iom nbcham | nd when it comes to the outrageous things
p141 | nb_ `[]n nb[n q_ ^ih‖n b[p_ nb_g g_[hm nb[n q_ ^ih‖n q[hn nb_g \[^fs _hioab il q_ ^ih‖n \_fc_p_ q_ ][h b[p_ nb_g | the fact that we don’t have them means that we don’t want them badly enough or we don’t believe we can have them
p141 | i | o
p141 | h^ [m ]l[ts [m nb[n cm | nd as crazy as that is
p141 | q_ qih‖n `ch^ _r]_jncihm ch | we won’t find exceptions in
p142 | nb_s‖l_ [h _rnl_g_ _r[gjf_ ch [ hog\_l i` q[sm | they’re an extreme example in a number of ways
p142 | _ih_ nb[n a_nm mig_nbcha _p_h nbioab nb_s ^ih‖n | eone that gets something even though they don’t
p142 | ^c^h‖n q[hn q[m aii^ l[nb_l nb[h \[^ | didn’t want was good rather than bad
p142 | ^i_mh‖n i``_l | doesn’t offer
p142 | cha nb_s ^ih‖n q[hn | ing they don’t want
p142 | [h^ nb[n mig_nbcha | and that something
p142 | nb_s ain qb[n nb_s ^c^h‖n q[hn | they got what they didn’t want
p143 | ^ih‖n q[hn | don’t want
p143 | [h^ mi | and so
p143 | ‖ff h_p_l a_n | ’ll never get
p143 | domn [ mchaf_ | just a single
p143 | nbche | think
p143 | ‖p_ `ioh^ ih_ | ’ve found one
p143 | olpcp[f | urvival
p143 | olpcp[f cm | urvival is
p143 | ni molpcp_ | to survive
p143 | m [ f[q i` nb_ ohcp_lm_ | s a law of the universe
p143 | sio‖^ nbche _p_lsnbcha qiof^ molpcp_ | you’d think everything would survive
p143 | mch]_ cn‖m hin ihfs qb[n _p_ls fcpcha nbcha q[hnm | since it’s not only what every living thing wants
p143 | cn‖m h_]_mm[ls | it’s necessary
p143 | olpcp[f cm | urvival is
p143 | p_ls ]il_ i` nb_cl \_cha | very core of their being
p143 | io‖^ nbche q_‖^ [ff | ou’d think we’d all
p143 | iol iqh q[sm | our own ways
p143 | b_ `[]n nb[n cn cmh‖n m_]ih^ h[nol_ ni | he fact that it isn’t second nature to
p144 | nb[n‖m m_]ih^ h[nol_ | that’s second nature
p144 | mmogcha nb_ | ssuming the
p144 | [q i` | aw of
p144 | mbiof^h‖n h__^ ni q[fe ni a_n [hsqb_l_ | shouldn’t need to walk to get anywhere
p144 | n‖m | t’s
p144 | ‖p_ ain [ ^_mcah `il [ | ’ve got a design for a
p144 | nb[n `o_f qb_h sio fiie [n biq go]b nb_s‖l_ qcffcha ni | that fuel when you look at how much they’re willing to
p144 | \[helojn]s | bankruptcy
p144 | h^ nb_ `[]n nb[n q_ ^ih‖n [ff molpcp_ | nd the fact that we don’t all survive
p144 | m_ _cnb_l | se either
p144 | [m q_‖l_ \ocfn [lioh^ molpcpcha q_ff | as we’re built around surviving well
p144 | n‖m [ ^_mcl_ q_ [ff ehiq biq ni ^i | t’s a desire we all know how to do
p145 | ^ih‖n n_ff g_ q_ molpcp_ nblioab iol ]bcf^l_h | don’t tell me we survive through our children
p145 | p_h c` | ven if
p145 | nb_ mj_]c_m | the species
p145 | b_s‖l_ domn aih_ | hey’re just gone
p145 | [h^ cn‖m hin \_][om | and it’s not becaus
p145 | b_s g[e_ oj iol `immcf `o_fm | hey make up our fossil fuels
p145 | h nb_ _h^ | n the end
p145 | cn‖m clihc] | it’s ironic
p145 | ^i_mh‖n a_n ih_ | doesn’t get one
p145 | oh^_lgchcha cnm ]il_ | undermining its core
p145 | _ qiof^h‖n b[p_ [ | e wouldn’t have a
p145 | [ mkocll_f | a squirrel
p145 | io qih‖n h__^ [ n[rc^_lgcmn | ou won’t need a taxidermist
p146 | ][h‖n _rjfil_ b | can’t explore h
p146 | \_ qliha \_][om_ q_ ][h‖n om_ _rnl_g_m | be wrong because we can’t use extremes
p146 | h^ q_ ][h‖n om_ _rnl_g_m \_][om_ | nd we can’t use extremes because
p146 | mb_ ^i_mh‖n g_[h [hs if^ m_f`cmbh_mm | she doesn’t mean any old selfishness
p146 | _ gomn \_ | e must be
p146 | h[f ch iol m_f`cmbh_mm | nal in our selfishness
p146 | _ ][h‖n domn \_ | e can’t just be
p147 | _ ][h‖n `il _r[gjf_ ^_hs | e can’t for example deny
p147 | ch [h _pifoncih[ls bcmnils i` n[echa qb[n cmh‖n iolm | in an evolutionary history of taking what isn’t ours
p147 | i` | of
p147 | mig_ncg_m i` ‗l[ncih[f‘ m_f` | sometimes of “rational” self
p147 | chn_l_mn q_ _gjfis_^ q[m ihfs ‗l[ncih[f‘ ch nb[n cn | interest we employed was only “rational” in that it
p148 | g_n b_l mn[h^[l^m i` ‗l[ncih[f | met her standards of “rational
p148 | chn_l_mn‘ \s | interest” by
p148 | q_l_h‖n [fq[sm nb_ li\omn ]l_[nol_m q_ `ch^ | weren’t always the robust creatures we find
p148 | oh[g\caoiom | unambiguous
p148 | domn [m nb_ qil^m | just as the words
p148 | ‖p_ [fl_[^s m[c^ g[e_ nb_ qil^m | ’ve already said make the words
p148 | ‖g m[scha hiq oh[g\caoiom | ’m saying now unambiguous
p148 | _ | e
p148 | q_‖l_ ][j[\f_ i` [ff milnm i` nbcham | we’re capable of all sorts of things
p148 | aii^ [h^ \[^ | good and bad
p148 | [al__m qcnb nbcm qb_h mb_ m[sm | agrees with this when she says
p148 | ‗ | “
p148 | c`_ cm acp_h ni | ife is given to
p148 | ]ihn_hn cm hin | content is not
p148 | ‘ | ”
p148 | i miinb_ nb_ ch]ihmcmn_h]s | o soothe the inconsistency
p148 | j_lb[jm | perhaps
p148 | [h^ ]iof^ b[p_ [^^_^ | and could have added
p148 | ‗ | “
p148 | il[fcns cm acp_h | orality is given
p149 | ni bcg | to him
p149 | ehiqcha [\ion cn cm hin | knowing about it is not
p149 | ‘ il ‗ | ” or “
p149 | nb_ ]bic]_ ni \_ gil[f cm hin | the choice to be moral is not
p149 | ‘ il mig_nbcha fce_ nb[n | ” or something like that
p149 | on mch]_ | ut since
p149 | b[n | hat
p149 | ‖p_ ^ih_ b_l_ cm n[e_ [h _rnl_g_ | ’ve done here is take an extreme
p149 | qbc]b | which
p149 | mojjiln_^ cn qcnb j_lnch_hn koin_m `lig nb_ bilm_‖m | supported it with pertinent quotes from the horse’s
p150 | ]lcnc]cmg | criticism
p150 | i cn‖m l[nb_l ]ihp_hc_hn `il b_l nb[n | o it’s rather convenient for her that
p150 | mb_ [lao_^ | she argued
p150 | q_ ][h‖n om_ _rnl_g_m | we can’t use extremes
p150 | b_ [lao_^ nb[n | he argued that
p150 | hin ‗i\d_]ncp_ | not “objective
p150 | ‘ [m `[l [m mb_ ^_g[h^_^ q_ om_ | ” as far as she demanded we use
p150 | mbiof^h‖n | shouldn’t
p151 | _rnl_g_m qb_h_p_l sio h__^ nb_g | extremes whenever you need them
p151 | [h^ ^ih‖n \inb_l | and don’t bother
p151 | ih‖n gcmm ion ih [h ijjilnohcn | on’t miss out on an opportunit
p152 | `[]n | fact
p152 | sio‖ff h__^ cn c` sio _p_l | you’ll need it if you ever
p152 | cn‖m [ qih^_l`of niif \_][om_ sio‖l_ [ffiq_^ ni jf[s qcnb siol ijjih_hn‖m [laog_hn ni ^cm]l_^cn cn | it’s a wonderful tool because you’re allowed to play with your opponent’s argument to discredit it
p152 | l[nb_l | rather
p153 | ‖m | ’s
p153 | cmcn ni | isit to
p153 | _[p_h | eaven
p153 | n‖m [ mbiln mnils [\ion [ g[h qbi ^c_m | t’s a short story about a man who dies
p155 | ‖m | ’s
p155 | [lnb‖m b_[p_h | arth’s heaven
p155 | b_ cm mj_]c[f | he is special
p155 | bcm cm | his is
p155 | qbc]b jichn q_ [al__ nb[n cn‖m lc^c]ofiom | which point we agree that it’s ridiculous
p156 | q_[p_ | weave
p156 | b_l_‖m mig_nbcha [\ion l_[f fc`_ jl_m_hn_^ [m [\mol^ nb[n‖m _h^_[lcha | here’s something about real life presented as absurd that’s endearing
p156 | mig_nbcha [\ion cn nb[n g[e_m om fip_ qb[n q_‖l_ \_cha nif^ | something about it that makes us love what we’re being told
p156 | b_ j[mm[a_ | he passage
p156 | cmh‖n domn m[l][mnc] | isn’t just sarcastic
p156 | sio ][h m__ nb_ fip_ | you can see the love
p156 | q[ch | wain
p156 | ]iojf_ q__em | couple weeks
p156 | [h^ qih^_l | and wonder
p156 | ‗ | “
p156 | b[n‖m nb_ jichn | hat’s the point
p156 | ‘ | ”
p156 | b_ | he
p157 | cn nb_ m[g_ q[s q_ _hdis \_cha ^lohe | it the same way we enjoy being drunk
p157 | [h^ nb_l_‖m | and there’s
p157 | b_l_‖m hi lcabn il qliha q[s ni ai [\ion | here’s no right or wrong way to go about
p158 | ig_nbcha fce_ | omething like
p158 | ‗ | “
p158 | f[n | lat
p158 | q[m nb_ \__‖m eh__m | was the bee’s knees
p158 | ‘ | ”
p158 | b_h | hen
p158 | ‗ | “
p158 | f[ni q[m nb_ \__‖m eh__m | lato was the bee’s knees
p158 | \__‖m eh__m [h [q`of fin | bee’s knees an awful lot
p158 | omo[ffs ch [h clihc] q[s nb[n | usually in an ironic way that
p158 | mojjim_ qb_h q_ \lcha oj | suppose when we bring up
p158 | f[ni | lato
p158 | nb[n‖m clihc] nii | that’s ironic too
p158 | ‘ | ”
p158 | g[^_ [ l_[mih_^ jichn | made a reasoned point
p158 | ‗ | “
p158 | ilnoh[n_fs `il nb_ \__ | ortunately for the bee
p158 | nb_ | the
p158 | b[l^fs qilnb g_hncihcha [m [ \__‖m eh__m | hardly worth mentioning as a bee’s knees
p159 | [h^ qile ip_lncg_ ni g[e_ j[sg_hnm | and work overtime to make payments
p159 | on b_ ][h‖n _p_h ^i nb[n \_][om_ b_‖m ]iij_^ oj ch nb_l[js [n nb_ bimjcn[f [h^ ][h‖n qile | ut he can’t even do that because he’s cooped up in therapy at the hospital and can’t work
p159 | [h^ `[ffm mi `[l ch | and falls so far in
p159 | n‖m [ mil_ mo\d_]n `il nb_ \__ | t’s a sore subject for the bee
p159 | b_ qbif_ mcno[ncih cm | he whole situation is
p159 | ih‖n \lcha oj nb_ \__‖m eh__m [a[ch | on’t bring up the bee’s knees again
p159 | h^ ^ih‖n \lcha oj | nd don’t bring up
p159 | f[ni _cnb_l | lato either
p159 | ‘ | ”
p159 | _n‖m nls [hinb_l | et’s try another
p159 | `iffiqcha nb_ m[g_ `ilgof[ | following the same formula
p161 | ‖m qile ch a_h_l[f | ’s work in general
p161 | m [ g[mn_l i` \inb moll_[fcmg [h^ m[l][mg | s a master of both surrealism and sarcasm
p161 | ihh_aon cmh‖n mi i\pciom | onnegut isn’t so obvious
p161 | mj__]b | speech
p161 | cnb jl[]nc]_ | ith practice
p161 | sio‖ff \_ [\f_ ni ^i nb[n nii | you’ll be able to do that too
p162 | i `[l | o far
p162 | q_‖p_ fiie_^ [n nqi j[lnm i` | we’ve looked at two parts of
p162 | ^_`_hmcp_ n[]nc]m | defensive tactics
p162 | b_m_ [l_h‖n | hese aren’t
p162 | b[p_h‖n \__h n[fecha i` ip_l[l]bcha nbcham | haven’t been talking of overarching things
p162 | nb_h q_‖p_ \__h n[fecha [\ion biq ni | then we’ve been talking about how to
p162 | [o^c_h]_ [h^ qbs cn‖m cgjiln[hn ni l_g_g\_l nb_g | audience and why it’s important to remember them
p163 | \_ siol iqh j_lmih | be your own person
p163 | b_ f[mn nbcha | he last thing
p163 | ‖^ fce_ ni n[fe | ’d like to talk
p163 | l_[]bcha nb_cl ^_mnch[ncih | reaching their destination
p163 | n‖m hin nb[n nb_s ]iof^h‖n g[e_ nb_ jichn | t’s not that they couldn’t make the point
p163 | cn‖m nb[n nb_s ain mi `[l i`` | it’s that they got so far off
p163 | nb_l_‖m hi bij_ i` a_nncha ni nb_ ai[f ch [ ncg_fs g[hh_l | there’s no hope of getting to the goal in a timely manner
p163 | inc]_ nb_ f[hao[a_ | otice the language
p163 | ‖g omc | ’m usi
p163 | n‖m hi []]c^_hn nb[n mi g[hs _rjl_mmcihm | t’s no accident that so many expressions
p164 | j[mm_ha_lm [fiha `il nb_ lc^_ | passengers along for the ride
p164 | io‖l_ [ j[mm_ha_l nii | ou’re a passenger too
p164 | \on [ liq^s ih_ nb[n‖m nlscha ni ]l[mb nb_ nl[ch | but a rowdy one that’s trying to crash the train
p164 | ` | f
p164 | [l_h‖n aicha ni nijjf_ nb_ nl[ch ip_l \s jombcha ih | aren’t going to topple the train over by pushing on
p165 | ni \_ ]f_[l c` cn q[mh‖n [fl_[^s | to be clear if it wasn’t already
p165 | ni ^_l[cf [h [laog_hn | to derail an argument
p166 | cm | is
p166 | \s cnm p_ls h[nol_ | by its very nature
p166 | [ ^_l[cfg_hn i` f[hao[a_ | a derailment of language
p166 | ‖ff | ’ll
p166 | qb[n | what
p166 | g_[h | mean
p166 | _n‖m fiie [n nb_ gimn jijof[l jbl[m_ ch nb_ bcmnils i` jbcfimijbs | et’s look at the most popular phrase in the history of philosophy
p166 | ‗ | “
p166 | nbche | think
p166 | ‘ | ”
p166 | n[ln \s [mecha qb_l_ q_ `ch^ nbcm | tart by asking where we find this
p166 | \_cha mi ohl_`ch_^ | being so unrefined
p166 | b_l_‖m [ ^_`chcn_ m_hm_ ch qbc]b | here’s a definite sense in which
p166 | f[hao[a_ | language
p166 | ‗ | “
p166 | nbche | think
p166 | l_g_g\_l_^ ni nolh i`` nb_ mnip_ | remembered to turn off the stove
p166 | ‘ ‗ | ” “
p166 | nbche | think
p166 | ‖g aicha ni nbliq oj | ’m going to throw up
p166 | ‘ ‗ | ” “
p166 | nbche [\ion b_l i`n_h | think about her often
p166 | ‘ il ch [hinb_l `ilg | ” or in another form
p166 | ‗ | “
p166 | nbioabn mi | thought so
p166 | ‘ | ”
p166 | h _[] | n eac
p166 | cm [ nl[hmcncp_ p_l\ | is a transitive verb
p166 | n‖m [ | t’s a
p167 | [s\_ nb[n‖m qb[n nb_s ][ff_^ ^_l[cfg_hn \_`il_ | aybe that’s what they called derailment before
p167 | cmh‖n nb_ cgjiln[hn j[ln [\ion nb_ m_hn_h]_ | isn’t the important part about the sentence
p167 | cn‖m domn n_ffcha biq nb_ mo\d_]n chn_l[]n_^ qcnb nb_ i\d_]n | it’s just telling how the subject interacted with the object
p167 | ‗ | “
p167 | nbche | think
p167 | ‘ | ”
p167 | ‗ | “
p167 | b[n ^i sio nbche | hat do you think
p167 | ‘ b_‖^ m[s | ” he’d say
p167 | ‗ | “
p167 | n ^i_mh‖n g[nn_l | t doesn’t matter
p167 | b[n g[nn_lm cm nb[n | hat matters is that
p167 | ^i | do
p167 | ‘ | ”
p167 | i ][h q_ cg[ach_ [ m]_h[lci qb_l_ q_ qiof^ m[s ‗ | o can we imagine a scenario where we would say “
p167 | nbche | think
p167 | ‘ | ”
p167 | oj | up
p167 | _ m[c^ | e said
p167 | ‗ | “
p167 | iol jli\f_g cm sio ^ih‖n nbche | our problem is you don’t think
p167 | ‘ | ”
p167 | i qbc]b | o which
p167 | l_mjih^_^ | responded
p167 | ‗ | “
p167 | nbche | think
p167 | ‘ | ”
p167 | i hiq | o now
p167 | cm nb_ q[s nb[n | is the way that
p167 | nb_ m[g_ [m ch | the same as in
p167 | ‗ | “
p167 | nbche nb_l_`il_ | think therefore
p167 | [g‘ | am”
p167 | b_ ^c``_l_h]_ | he difference
p167 | m__ cm nb[n gch_ | see is that mine
p167 | ‖ cm hin | ’ is not
p167 | s ^[^ | y dad
p168 | ^c^h‖n qcmb ni m[s nb[n | didn’t wish to say that
p168 | b[p_ fcn_l[ffs hi \l[ch []ncpcns | have literally no brain activity
p168 | _ q[m [`n_l | e was after
p168 | ‗ | “
p168 | iol jli\f_g cm sio ^ih‖n nbche nbcham nblioab | our problem is you don’t think things through
p168 | ‘ | ”
p168 | i qbc]b gs l_mjihm_ cm nb_l_`il_ | o which my response is therefore
p168 | ‗ | “
p168 | nbche nbcham nblioab | think things through
p168 | ‘ | ”
p168 | n‖m | t’s
p168 | b_ m_]ih^ _r[gjf_ cm nbcm | he second example is this
p168 | ‗ | “
p168 | b[n ^i sio ^i qb_h sio fi]e siolm_f` ch nb[n liig | hat do you do when you lock yourself in that room
p168 | ‘  ‗ | ”  “
p168 | nbche | think
p168 | ‘ | ”
p168 | ‖ | ’
p168 | cn ^i_mh‖n g[nn_l qb[n | it doesn’t matter what
p168 | nbche | think
p168 | cn‖m domn qb[n | it’s just what
p168 | ^i qb_h | do when
p168 | ‖g fi]e_^ ch nb[n liig | ’m locked in that room
p168 | m nb_l_ [ ^c``_l_h]_ \_nq__h nbcm [h^ | s there a difference between this and
p168 | _m][ln_m‖ | escartes’
p168 | cnm_f` cm hin qb[n‖m []]igjfcmb_^ \s \_cha fi]e_^ ch nb_ liig | itself is not what’s accomplished by being locked in the room
p168 | cn‖m nbchecha [\ion nbcham | it’s thinking about things
p168 | cnb | ith
p168 | ‖ | ’
p168 | ‗ | “
p168 | nbche | think
p168 | ‘ ni il^ch[ls f[hao[a_ | ” to ordinary language
p168 | ][h ihfs cg[ach_ [h chm[h_ g[h ih [ mc^_q[fe | can only imagine an insane man on a sidewalk
p168 | mbioncha | shouting
p168 | ‗ | “
p168 | nbche | think
p168 | ‘ [n | ” at
p169 | \s | by
p169 | ig_ih_ gcabn [me | omeone might ask
p169 | ‗ | “
p169 | \ion qb[n | bout what
p169 | ‘ [h^ nb_ g[h qiof^ m[s | ” and the man would say
p169 | ‗ | “
p169 | i_mh‖n g[nn_l | oesn’t matter
p169 | omn | ust
p169 | nbche | think
p169 | mh‖n nb[n [g[tcha | sn’t that amazing
p169 | ‘ | ”
p169 | b[n jimmc\f_ om_ ]iof^ nbcm | hat possible use could this
p169 | ‗ | “
p169 | nbche | think
p169 | ‘ b[p_ | ” have
p169 | _ijf_ qiof^ fiie [n nb_ g[h | eople would look at the man
p169 | ]ih`om_^ | confused
p169 | [h^ nb[n‖m [\ion nb_ ncg_ nb_s‖^ ]ig_ ni | and that’s about the time they’d come to
p169 | chp_hn_^ [ qbif_ h_q m_hm_ i` | invented a whole new sense of
p169 | ‗ | “
p169 | nbche | think
p169 | ‘ nb[n b[^ h_p_l \__h om_^ \_`il_ | ” that had never been used before
p169 | n q[m [ | t was a
p169 | qb_h sio m__ \fo_ | when you see blue
p169 | iq ^i q_ ehiq nb_s‖l_ | ow do we know they’re
p169 | ‗ | “
p169 | b_ mes cm p_ls alog`_f ni^[s | he sky is very grumfel today
p169 | ‘  ‗ | ”  “
p169 | b | h
p169 | nbche cn‖m | think it’s
p170 | ‘ | ”
p170 | io m__ | ou see
p170 | qb_h | when
p170 | n_ff sio | tell you
p170 | ‗ | “
p170 | nbche [\ion b_l i`n_h | think about her often
p170 | ‘ cn cmh‖n [n [ff h_]_mm[ls nb[n sio ehiq qb[n cn cm | ” it isn’t at all necessary that you know what it is
p170 | g_[hm ‗mn[l_ i`` chni nb_ ^cmn[h]_ qcnb [ `olliq_^ \liq | means “stare off into the distance with a furrowed brow
p170 | ‘ | ”
p170 | b[n | hat
p170 | cm ^i_mh‖n g[nn_l | is doesn’t matter
p170 | ‖ | ’
p170 | cmh‖n [ qil^ ch [hs f[hao[a_ [n [ff | isn’t a word in any language at all
p170 | \fo_ | blue
p170 | _m][ln_m‖ | escartes’
p170 | q[s | way
p170 | h^ \_][om_ cn‖m qlcnn_h [h^ m[c^ nb_ m[g_ | nd because it’s written and said the same
p170 | b[p_ ch iol il^ch[ls f[hao[a_ | have in our ordinary language
p170 | on cn ^i_mh‖n | ut it doesn’t
p170 | n b[m | t has
p170 | ‗ | “
p170 | nbche‘ ch il^ch[ls f[hao[a_ nb[h | think” in ordinary language than
p171 | nbche q_‖^ | think we’d
p171 | l mig_nbcha fce_ nb[n | r something like that
p171 | [h^ mi ih | and so on
p171 | on cn‖m mncff | ut it’s still
p171 | _ domn ^ih‖n | e just don’t
p171 | [m q_ [mmi]c[n_ | as we associate
p171 | _m][ln_m‖ | escartes’
p171 | h^ nb[n‖m biq | nd that’s how
p171 | _m][ln_m | escartes
p172 | nbchecha nb[n q_‖l_ mncff n[fecha [\ion | thinking that we’re still talking about
p172 | ]ih^o]nil | conductor
p172 | ojjim_ sio‖l_ [laocha qcnb mig_ih_ | uppose you’re arguing with someone
p172 | q[m aii^ | was good
p172 | [h^ sio m[s cn q[mh‖n | and you say it wasn’t
p172 | b_s \lcha | hey bring
p172 | _pc^_h]_ nb[n cn q[mh‖n aii^ | evidence that it wasn’t good
p172 | iq | ow
p172 | nbcm cm [ g[nn_l i` ijchcih | this is a matter of opinion
p172 | [h^ nb_l_‖m hi mol_ q[s ni ]ig_ ni [ | and there’s no sure way to come to a
p172 | \_][om_ nb_s‖l_ [\ion nijc]m q_ _hdis ^cm]ommcha | because they’re about topics we enjoy discussing
p172 | [h^ mi ^ih‖n nbche nb[n [ g[nn_l i` ijchcih ][h‖n il mbiof^h‖n \_ [lao_^ | and so don’t think that a matter of opinion can’t or shouldn’t be argued
p173 | j_l`_]n ]b[l[]n_lm | perfect characters
p173 | nb[n‖m mig_nbcha sio ][h \lcha oj | that’s something you can bring up
p173 | jichn | point
p173 | [h^ mi ih | and so on
p173 | hs i` nb_ n_]bhcko_m | ny of the techniques
p173 | ‖p_ [fl_[^s | ’ve already
p174 | _r[gjf_ | example
p174 | sio [l_ n[fecha [\ion [ gipc_ nb[n‖m [ fip_ | you are talking about a movie that’s a love
p174 | _ cmh‖n | e isn’t
p174 | _rn_hmcih ][h‖n \_ nio]bcha fce_ nbcm | extension can’t be touching like this
p174 | \_][om_ cn ^i_mh‖n j_lm_p_l_ \s ip_l]igcha ch]l_^c\f_ | because it doesn’t persevere by overcoming incredible
p174 | ^m | ds
p174 | b[n‖m qb[n g[e_m cn _p_ls | hat’s what makes it every
p175 | \on qcmb q_ b[^ _rnl[il^ch[ls fip_ | but wish we had extraordinary love
p175 | \_][om_ nb[n‖m | because that’s
p175 | ^_mnlo]ncp_ [g\cncihm | destructive ambitions
p175 | h^ [hsih_ qbi ^i_mh‖n | nd anyone who doesn’t
p175 | nb_l_‖m mig_nbcha qliha qcnb | there’s something wrong with
p176 | oj ch ^cm]ommcih | up in discussion
p176 | b_s m[s | hey say
p176 | ‗ | “
p176 | ilh mo\doa[n_m | orn subjugates
p176 | mbiof^ \_ | should be
p176 | ‘ | ”
p176 | b[n nb_s ^ih‖n m[s cm nb_s ^ih‖n g_[h | hat they don’t say is they don’t mean
p176 | g_[h ni ch]fo^_ jilh mn[lm | mean to include porn stars
p176 | \on b[p_h‖n nbioabn | but haven’t thought
p176 | qbi ^c^h‖n | who didn’t
p176 | ni qiof^h‖n b[p_ ^ih_ cn | to wouldn’t have done it
p176 | ` | f
p176 | [h^ nb[n‖m nb_cl lcabn | and that’s their right
p176 | b_ cmmo_ i` jilh mo\doa[ncha qig_h b[m hinbcha ni ^i qcnb jilhial[jbs cnm_f` | he issue of porn subjugating women has nothing to do with pornography itself
p176 | n‖m | t’s
p176 | jbcfimijbs | philosophy
p176 | b_ l_[mih nb_s ^ih‖n g_hncih nbcm cm | he reason they don’t mention this is
p176 | _ls j_lmo[mcp_ mno`` | ery persuasive stuff
p176 | h^ cn‖m j_lmo[mcp_h_mm | nd it’s persuasiveness
p177 | q_‖l_ [`n_l b_l_ | we’re after here
p177 | b_h | hen
p177 | ‖p_ b[^ ^cm]ommcihm fce_ nbcm [\ion | ’ve had discussions like this about
p177 | qcnb [ jcnc`of | with a pitiful
p177 | ‗ | “
p177 | _ff | ell
p177 | fce_ cn | like it
p177 | ‘ | ”
p177 | b_ | he
p177 | [^gcnn[h]_ i` _p_lsnbcha | admittance of everything
p177 | ‖p_ [lao_^ | ’ve argued
p177 | ^ih‖n h__^ ni ]b[ha_ nb_ ‗ | don’t need to change the “
p177 | fce_ cn‘ j[ln | like it” part
p177 | domn h__^ nb_g ni [^gcn | just need them to admit
p177 | ‖g lcabn | ’m right
p177 | b_ m[g_ ai_m `il nb_ `_q ncg_m gs ijjih_hn b[m [ fcnnf_ gil_ h_lp_ [h^ m[sm | he same goes for the few times my opponent has a little more nerve and says
p177 | ‗ | “
p177 | io b[p_ siol ijchcih [h^ | ou have your opinion and
p177 | b[p_ gch_ | have mine
p177 | ‘ | ”
p177 | b[n ^i_mh‖n | hat doesn’t
p177 | h_ i` nb_ lof_m ch ]b_mm cm | ne of the rules in chess is
p177 | c` siol echa cmh‖n ch ]b_]e \on cn ][h‖n gip_ | if your king isn’t in check but it can’t move
p177 | [h^ sio ][h‖n gip_ [hs | and you can’t move any
p178 | domn \_][om_ cn‖m [ mn[f_g[n_ ^i_mh‖n g_[h | just because it’s a stalemate doesn’t mean
p178 | ^c^h‖n | didn’t
p178 | ^_`_hmcp_ gip_ nb[n ihfs g_[hm gs ijjih_hn ^c^h‖n | defensive move that only means my opponent didn’t
p178 | fimn | lost
p178 | [h^ nb[n‖m [ff nb_l_ cm ni cn | and that’s all there is to it
p178 | `il ^cmfcecha nb_ gipc_ ]igj[l_^ ni gs ijjih_hn‖m | for disliking the movie compared to my opponent’s
p178 | ^i_mh‖n b[p_ | doesn’t have
p179 | b[jj_hm qb_h siol ijjih_hn ^i_mh‖n | happens when your opponent doesn’t
p179 | _l[cfcha nb_ nl[ch q[mh‖n _hioab | erailing the train wasn’t enough
p179 | io h__^ ni jon ^iqh mi g[hs nl[]em nb[n nb_ nl[ch ][h‖n a_n ^iqh [hs i` nb_g | ou need to put down so many tracks that the train can’t get down any of them
p179 | bcm cm qb_l_ g[hs i` nb_ niifm q_‖p_ | his is where many of the tools we’ve
p180 | [^p[hn[a_ i` qb[n cn cmh‖n | advantage of what it isn’t
p180 | on nb_m_ nbcham qih‖n | ut these things won’t
p180 | ][m_m | cases
p180 | ]igjf_n_fs ^cm]l_^cncha nb_cl [laog_hn cmh‖n | completely discrediting their argument isn’t
p180 | _n‖m ai \[]e ni nb[n fip_ mnils gipc_ | et’s go back to that love story movie
p180 | \on | but
p180 | ncl[^_ | tirade
p180 | _ gcabn mn[ln qcnb | e might start with
p180 | ‗ | “
p180 | [al__ nb[n cn‖m [ nlofs | agree that it’s a truly
p181 | a nb_ moh cm | g the sun is
p181 | n‖m ^c``c]ofn `il | t’s difficult for
p181 | ‗ | “
p181 | h nij i` [ff nb[n sio‖l_ cahilcha `l__^ig | n top of all that you’re ignoring freedom
p181 | clmn | irst
p181 | sio‖l_ cahilcha nb_ `l__^ig i` _[]b [h^ _p_ls | you’re ignoring the freedom of each and every
p181 | sio‖l_ cahilcha n | you’re ignoring t
p182 | sio ^ih‖n q[hn ni n[e_ [q[s nb[n lcabn | you don’t want to take away that right
p182 | \on cn ]ih`om_m g_ qbs sio ^ih‖n gch^ nb[n nb[n‖m biq sio ]ig_ i`` | but it confuses me why you don’t mind that that’s how you come off
p182 | n‖m fce_ | t’s like
p182 | g[^_ [hs m_hmc\f_ jichn [n [ff | made any sensible point at all
p182 | n‖m aii^ ni \_ | t’s good to be
p182 | qcnbion \_l[ncha _p_lsih_ nb[n gcabn ][l_ [m q_ff | without berating everyone that might care as well
p182 | ‘ | ”
p182 | iol ijjih_hn‖m [laog_hn [h cmmo_ i` lcabnm | our opponent’s argument an issue of rights
p182 | \inb i` | both of
p183 | nb_ gipc_ il cn qih‖n | the movie or it won’t
p183 | ` cn‖m \[]e ni nb_ gipc_ | f it’s back to the movie
p183 | nb_h sio‖l_ _cnb_l \[]e qb_l_ sio mn[ln_^ [h^ sio ][h ^i | then you’re either back where you started and you can do
p183 | if_ nbcha [a[ch | ole thing again
p183 | il sio‖l_ [n nb[n jichn qb_l_ siol ijjih_hn m[sm | or you’re at that point where your opponent says
p183 | ‗ | “
p183 | n‖m [ g[nn_l i` ijchcih | t’s a matter of opinion
p183 | ‘ [h^ sio qch | ” and you win
p183 | ` cn‖m hin \[]e ni nb_ gipc_ | f it’s not back to the movie
p183 | nb_h cn‖m fce_fs [ | then it’s likely a
p183 | q[hn ni mbiq nb[n sio‖l_ qliha \s acpcha [ l_ | want to show that you’re wrong by giving a re
p183 | [\ion bigim_ro[fm ni [ bigijbi\_ | about homosexuals to a homophobe
p183 | b_s m[s | hey say
p183 | ‗ | “
p183 | b[p_ jf_hns i` a[s `lc_h^m | have plenty of gay friends
p183 | ‘ il mig_nbcha [fiha nbim_ fch_m | ” or something along those lines
p183 | ff sio h__^ ni ^i cm jichn ion nb[n cn‖m | ll you need to do is point out that it’s
p183 | nb_s‖l_ m[scha | they’re saying
p184 | gcabn nls | might try
p184 | nb_s ][h‖n mj_[e qcnbion omcha f[hao[a_ | they can’t speak without using language
p184 | ‖ al_[n_mn | ’ greatest
p184 | qcnb [\mifon_fs [hsnbcha | with absolutely anything
p184 | \on f_n‖m mqcn]b lif_m qcnb | but let’s switch roles with
p184 | ‗ | “
p184 | l__^ig cm domn [ qil^ | reedom is just a word
p184 | n‖m hi | t’s no
p184 | j_ijf_ b[p_ \_][om_ cn‖m hin [hsnbcha | people have because it’s not anything
p184 | l c` cn cm mig_nbcha | r if it is something
p184 | cn‖m hin fce_ q_ ][h ehiq i` cn | it’s not like we can know of it
p184 | l c` q_ ][h ehiq i` cn | r if we can know of it
p184 | cn‖m hin fce_ q_ ][h n[fe [\ion cn | it’s not like we can talk about it
p185 | omcha nb_ qil^ | using the word
p185 | n‖m [ qil^ [n cnm p_ls _mm_h]_ | t’s a word at its very essence
p185 | h^ ch nbcm ][m_ | nd in this case
p185 | cn‖m [ qil^ nb[n sio‖l_ | it’s a word that you’re
p185 | ][h‖n i``_l _hfcabn_hcha _hn_ln[chg_hn \_][om_ cn‖m `ilainn_h biq ni acp_ cn | can’t offer enlightening entertainment because it’s forgotten how to give it
p185 | h^ cn‖m | nd it’s
p185 | q[m jli^o]_^ | was produced
p185 | il^m il hi qil^m | ords or no words
p185 | nb[n‖m [ qilf^ | that’s a world
p185 | nb[n‖m q[n]bcha nb_ i]_[h _p[jil[n_ chni [ ^_m_ln | that’s watching the ocean evaporate into a desert
p185 | ‖g m]l[g\fcha `il [hs jo^^f_ | ’m scrambling for any puddle
p185 | ][h `ch^ \_`il_ cn‖m [ff aih_ | can find before it’s all gone
p185 | io ][h ][ff | ou can call
p185 | qih‖n ]b[ha_ nb_ `_[l | won’t change the fear
p185 | `__f | feel
p185 | h^ ohncf cn m__gm bij_f_mm | nd until it seems hopeless
p185 | ‖g aicha ni `c | ’m going to fi
p186 | gipc_ `o]echa mo]em | movie fucking sucks
p186 | ‘ | ”
p186 | nb_s‖l_ jf[scha qcnb qil^m [h^ nb_ qbif_ nbcha | they’re playing with words and the whole thing
p186 | i` nb_ nbcham | of the things
p186 | fip_ | love
p186 | ^c^h‖n g_[h nb[n | didn’t mean that
p186 | ‖^ mnij omcha cn ni ^_fch_[n_ [laog_hnm | ’d stop using it to delineate arguments
p186 | iq [hsih_ nb[n ][h‖n l_[^ | ow anyone that can’t read
p187 | ‖g ]f_[lfs omcha cn ch il^_l ni ^cm]l_^cn g_ [h^ gs | ’m clearly using it in order to discredit me and my
p187 | [h^ `il [ff | and for all
p187 | _m | es
p187 | kocn jbcfimijbs | quit philosophy
p187 | on | ut
p187 | ‖g gil_ nb[h | ’m more than
p188 | m | s
p188 | ‖p_ m[c^ \_`il_ | ’ve said before
p188 | [laog_hn[ncih [h^ | argumentation and
p188 | ]b[jn_l | chapter
p188 | ‖g aicha ni mogg[lct_ | ’m going to summarize
p188 | c]]if | iccol
p188 | ‖m | ’s
p188 | _mn[\fcmb_^ [onbilcnc_m | established authorities
p188 | n‖m _[mc_l ni chb_lcn [onbilcns nb[h cn cm ni g[e_ cn | t’s easier to inherit authority than it is to make it
p188 | m fiha [m sio ^ih‖n m | s long as you don’t s
p189 | il nb_s qih‖n \_][om_ nb_s‖l_ hin om_^ ni b[pcha [h [onbilcns | or they won’t because they’re not used to having an authority
p189 | nbcham | things
p189 | io‖ff [fq[sm b[p_ _h_gc_m ch nbim_ qbi | ou’ll always have enemies in those who
p189 | ch nbcham nb_s b[p_h‖n | in things they haven’t
p189 | h mqcn]bcha ni sio `il mig_nbcha \_nn_l | n switching to you for something better
p189 | nb_s‖p_ ain | they’ve got
p190 | i n[e_ ][l_ i` l_\onn[fm _[lfs | o take care of rebuttals early
p190 | \_][om_ sio ][h‖n | because you can’t
p190 | bim_ qbi [l_h‖n []]omnig_^ ni [onbilcns [l_ | hose who aren’t accustomed to authority are
p190 | j_ijf_ ^ih‖n | people don’t
p191 | _ | e
p191 | \on nb_s‖ff | but they’ll
p191 | li]e_lm nb[n | rockers that
p191 | lcnnh_s | rittney
p191 | j_[lm‖ gomc] q[m []no[ffs | pears’ music was actually
p191 | siol jichn [a[ch qb_h_p_l mig_ih_ ^cm[al__m | your point again whenever someone disagrees
p191 | ‖^ ao_mm [lioh^ nqi gchon_m | ’d guess around two minutes
p191 | [n qbc]b jichn sio‖ff b[p_ | at which point you’ll have
p192 | ijjih_hn ni nb_cl fimm | opponent to their loss
p192 | b[n‖m nb_ ech^ | hat’s the kind
p192 | mcno[ncihm qb_l_ cn‖m nb_cl qil^ [a[chmn siolm | situations where it’s their word against yours
p192 | il | or
p192 | [`n_lq[l^ | afterward
p192 | il _r[gjf_ | or example
p192 | cn‖m p_ls ^c``c]ofn ni qch [h [laog_hn qb_l_ cn‖m siol qil^ [a[chmn siol ijjih_hn‖m | it’s very difficult to win an argument where it’s your word against your opponent’s
p192 | \on c` sio | but if you
p193 | nb_cl [onbilcns | their authority
p193 | b_ l_[mih cm nb[n sio b[p_h‖n | he reason is that you haven’t
p193 | qbif_ i` nb_ [laog_hn | whole of the argument
p193 | [h^ nb[n‖m biq cn qcff ]iff[jm_ | and that’s how it will collapse
p193 | on nb[n ^i_mh‖n g_[h nbim_ [onbilcnc_m [l_ fis[f ni | ut that doesn’t mean those authorities are loyal to
p194 | \on ^ih‖n ]iohn ih fo | but don’t count on lu
p194 | ijjilnohcnc_m [m q_ff | opportunities as well
p194 | [h^ c` sio‖l_ fo]es _hioab ni \_ fo]es | and if you’re lucky enough to be lucky
p194 | cn qiof^ \_ [ mb[g_ c` sio b[^h‖n nb_ | it would be a shame if you hadn’t the
p195 | [onbilcnc_m | authorities
p195 | \_][om_ c` sio ][h‖n \_ mnliha_l nb[h | because if you can’t be stronger than
p195 | ^ih‖n jl[]nc]_ aicha \_sih^ nbim_ inb_l [onbilcnc_m | don’t practice going beyond those other authorities
p195 | nb_g | them
p195 | on ih]_ sio a_n nb_ b[ha i` cn | ut once you get the hang of it
p195 | cn‖m mgiinb | it’s smooth
p196 | \ocf^cha _hioab _mn__g ni [lao_ jo\fc]fs | building enough esteem to argue publicly
p196 | n‖m ihfs | t’s only
p197 | cmh‖n [\ion qbi cm lcabn | isn’t about who is right
p197 | n‖m [\ion sio hin b[pcha nb_ | t’s about you not having the
p198 | ` nbim_ j_ijf_ [h^ nb_s‖ff n_[l sio | f those people and they’ll tear you
p198 | nb_g ni \_b[p_ [m sio qcmb | them to behave as you wish
p198 | sio‖ff h_p_l ^igch[n_ | you’ll never dominate
p198 | nblioab ]lo_fns cmh‖ | through cruelty isn’
p198 | [hsq[s | anyway
p198 | hin ch nb_ m_hm_ q_‖l_ omcha cn hiq | not in the sense we’re using it now
p198 | \_][om_ | because
p199 | q_[lm ih j_ijf_‖m | wears on people’s
p199 | ncg_ | time
p199 | [h^ nb_s‖ff l_\_f il [n f_[mn mboh sio \_`il_ sio [jjli[]b lb_nilc][f [onbilcns | and they’ll rebel or at least shun you before you approach rhetorical authority
p199 | io ][h‖n l_fs ih | ou can’t rely on
p199 | nb_ f[nn_l \_][om_ sio‖p_ \__h | the latter because you’ve been
p199 | nb_ [o^c_h]_ il sio‖ff b[p_ hi bij_ ch [ fimcha mcno[ncih | the audience or you’ll have no hope in a losing situation
p199 | [h^ sio ][h‖n [pic^ fimcha | and you can’t avoid losing
p199 | mi a_n om_^ ni | so get used to
p200 | [o^c_h]_‖m nlomn [h^ [``_]ncih | audience’s trust and affection
p200 | on ^ih‖n \_ mgcnn_h | ut don’t be smitten
p201 | sio qih‖n b[p_ [hsnbcha ni qi | you won’t have anything to wo
p201 | [laog_hnm | arguments
p201 | h^ sio ][h‖n b[p_ ih_ qcn | nd you can’t have one wit
p202 | [onbilcnc_m [h^ g[chn[ch cn jl_nns q_ff | authorities and maintain it pretty well
p202 | sio ][h‖n l_[ffs | you can’t really
p202 | ` | f
p202 | jon [ ^iff[l ch [ `lc_h^‖m jcaas \[he | put a dollar in a friend’s piggy bank
p202 | q_[e_l nb[h [h [onbilcns nb[n ^i_mh‖n \_fiha ni cnm | weaker than an authority that doesn’t belong to its
p202 | nb[n | that
p202 | c` sio ^ih‖n b[p_ cn | if you don’t have it
p203 | j_ijf_ nb[n ][h‖n b_fj bcg | people that can’t help him
p203 | p_h qb_h sio‖l_ hin | ven when you’re not
p203 | [onbilcns | authority
p203 | h^ cn‖m jl[]nc]_ `il hin ihfs qchhcha | nd it’s practice for not only winning
p203 | \on | but
p204 | ni j_ijf_ | to people
p204 | [h^ sio‖l_ _cnb_l p_ls `ilnoh[n_ il mcgjfs | and you’re either very fortunate or simply
p205 | ii^h_mm ch siol []ncihm | oodness in your actions
p205 | h^ cn‖m hin domn aii^h_mm | nd it’s not just goodness
p205 | cgjim_^ b[h^c][jm | imposed handicaps
p205 | ehiq cn‖m jl[cm_qilnbs ni b[p_ _[]b i` nb_m_ nbcham | know it’s praiseworthy to have each of these things
p205 | \on mch]_ cn‖m c | but since it’s i
p206 | nb_ lcm_ i` ‗ | the rise of “
p206 | [lrcmg | arxism
p206 | ‘ [h^ [`n_l | ” and after
p206 | ]igg_hn_^ nb[n c` nb[n‖m qb[n | commented that if that’s what
p206 | [lrcmg cm | arxism is
p206 | b_ | he
p206 | [lf | arl
p206 | _r[gjf_ | example
p206 | [h^ nbioab b_ ^c^h‖n fcp_ ni m__ cn | and though he didn’t live to see it
p206 | [m `[l [m | as far as
p206 | ih‖n b_mcn[n_ ni \_ lonbf_mm il ]lo_f qb_h | on’t hesitate to be ruthless or cruel when
p207 | \[llc_l `il j_ijf_ nb[h fip_ | barrier for people than love
p207 | qb_h sio ][h‖n \_ \inb fip_^ [h^ `_[l_^ | when you can’t be both loved and feared
p207 | cn‖m \_nn_l ni \_ `_[l_^ | it’s better to be feared
p207 | on g[e_ | ut make
p207 | qile | work
p207 | [chn[ch nb_cl nlomn | aintain their trust
p207 | [h^ sio‖ff [pic^ \_cha | and you’ll avoid being
p208 | jichn i` fscha | point of lying
p208 | ` sio‖l_ mg[ln | f you’re smart
p208 | sio‖ff n_ff nb_ nlonb | you’ll tell the truth
p208 | cn‖m [^p[hn[a_iom ni [jj_[l bih_mn | it’s advantageous to appear honest
p208 | [h^ sio mbiof^ | and you should
p208 | qcffcha ni \offmbcn c` cn‖m gil_ \_h_`c]c[f | willing to bullshit if it’s more beneficial
p208 | p_ls\i^s | verybody
p208 | ih‖n _p_l nls ni ^_mnlis nb_ [onbilcns i` | on’t ever try to destroy the authority of
p208 | ‖n ^_mnlis nb_ [onbilcns i` mig_ih_ qbi l_fc_m ih | ’t destroy the authority of someone who relies on
p209 | mnliha_mn aos ch nb_ liig | strongest guy in the room
p209 | il \_]ig_ mig_ih_‖m | or become someone’s
p209 | sio‖p_ \__h nb_l_ \_`il_ | you’ve been there before
p209 | on c` nb_cl | ut if their
p209 | hin siol [ffs qchm | not your ally wins
p209 | nb_s‖ff \_ al[n_`of [h^ `__f | they’ll be grateful and feel
p210 | ` siol `lc_h^m‖ c^_[m [l_ aii^ [h^ | f your friends’ ideas are good and
p210 | `lc_h^m | friends
p210 | sio‖ff _h^ oj qcnb hinbcha \on [mm | you’ll end up with nothing but ass
p210 | io gomn mbiq nb[n sio [l_h‖n [`l[c^ i` ]lcnc]cmg | ou must show that you aren’t afraid of criticism
p210 | \on sio gomnh‖n f_n domn [hsih_ ]lcnc]ct_ sio | but you mustn’t let just anyone criticize you
p210 | il j_ijf_ qih‖n | or people won’t
p211 | gil_ [onbilcns nb[h sio b[p_ | more authority than you have
p211 | il nb_s‖ff nls ni n[e_ siolm | or they’ll try to take yours
p211 | _ijf_ [l_ domn mi mkoclgs | eople are just so squirmy
p211 | [h^ nb_s‖ff oh^_lgch_ siol [onbilcns c` sio ^ih‖n `il]_ nb_g ni | and they’ll undermine your authority if you don’t force them to
p211 | on ehiq nb[n cn‖m ^cmal[]_`of ni fim_ [ff siol [onbilcns | ut know that it’s disgraceful to lose all your authority
p211 | ni l_a[ch | to regain
p211 | ` sio fim_ cn | f you lose it
p211 | cn‖m hin \[^ fo]e | it’s not bad luck
p211 | cn‖m hin [hsih_‖m `[ofn \on siol iqh | it’s not anyone’s fault but your own
p211 | [tch_mm \lio | aziness brou
p211 | siol ^iqh`[ff | your downfall
p211 | \_][om_ sio ^c^h‖n n[e_ b__^ [h^ jl[]nc]_ siol [ln | because you didn’t take heed and practice your art
p211 | n‖m ^cmal[]_`of \_][om_ siol _ai | t’s disgraceful because your ego
p212 | ]ihnlif | control
p212 | mi cn‖m \_nn_l ni \_ \if^ nb[h ncgc^ | so it’s better to be bold than timid
p212 | \_][om_ | because
p213 | domnc`c_m nb_ g_[hm | justifies the means
p213 | [h^ | and
p213 | ‖g mol_ cn qcff | ’m sure it will
p213 | g_nbi^m i` [laog_hn[ncih | methods of argumentation
p213 | ‖g acpcha sio mcgcf[lfs | ’m giving you similarly
p213 | ^ih‖n nbche i` cn nb[n q[s | don’t think of it that way
p213 | ^i | do
p213 | g_ | me
p213 | b_ c^_[ \_bch^ ‗nb_ _h^ domnc`c_m nb_ g_[hm‘ cm nb[n sio domnc`s ^icha mig_nbcha | he idea behind “the end justifies the means” is that you justify doing something
p213 | nb_l_ cm hi _h^ ni c^_ifiac_m | there is no end to ideologies
p213 | _‖l_ nlscha ni qch | e’re trying to win
p213 | q_‖l_ nlscha ni a[ch lb_nilc][f [onbilcns | we’re trying to gain rhetorical authority
p213 | ii | oo
p213 | ^i_mh‖n _hn_l chni nb_ g[nn_l | doesn’t enter into the matter
p213 | i nb_ `[]n nb[n q_ g[s ^i mig_nbcha gil[ffs il mi]c[ffs \[^ ^i_mh‖n g[nn_l | o the fact that we may do something morally or socially bad doesn’t matter
p213 | _ [l_h‖n nlscha ni | e aren’t trying to
p213 | cggil[fcns | immorality
p213 | _‖l_ | e’re
p213 | qchhcha [m aii^ | winning as good
p213 | mi nb[n ‗nb_ _h^ domn | so that “the end just
p214 | g_[hm‘ cm hin [ gil[f g[nn_l | means” is not a moral matter
p214 | h nb[n ][m_ | n that case
p214 | _p_ls mn_j | every step
p214 | []bc[p_ffc [h^ | achiavelli and
p214 | a[p_ cm aii^ | gave is good
p214 | _ [l_h‖n | e aren’t
p214 | g_nbi^m nb[n q_ acp_ | methods that we give
p214 | b[n‖m `ch_ | hat’s fine
p214 | ih‖n om_ nb_g | on’t use them
p214 | \_ gil[f | be moral
p214 | h^ [m nb[n cm nb_ ][m_ | nd as that is the case
p214 | ‖ff cgjl_mm ojih | ’ll impress upon
p215 | h__^ ni domnc`s aip_lhg_hn‖m cggil[fcns | need to justify government’s immorality
p215 | mch]_ [ff nb[n | since all that
p215 | h \s om | n by us
p215 | on nb[n cm qbs | ut that is why
p215 | qih‖n | won’t
p215 | sio‖l_ mncff mo\d_]n ni nb_ ^_\[n_ [m fiha [m sio mbiq | you’re still subject to the debate as long as you show
p215 | nbion [ `cabn | thout a fight
p215 | b[n‖m nb_ ]imn i` ]ihmcmn_hn aii^h_mm | hat’s the cost of consistent goodness
p215 | ‗ | “
p215 | cp_ ohni | ive unto
p215 | [_m[l qb[n cm | aesar what is
p215 | [_m[l‖m | aesar’s
p215 | ‘ q[mh‖n domn [ mg[ln[mm [hmq_l | ” wasn’t just a smartass answer
p215 | _mom a[p_ ni | esus gave to
p215 | on \[]e ni ‗nb_ _h^ domnc`c_m nb_ g_[hm | ut back to “the end justifies the means
p215 | ‘ | ”
p216 | qbc]b cm ^[ha_liom \_][om_ qbcf_ ecffcha cmh‖n | which is dangerous because while killing isn’t
p216 | [l_ | are
p216 | [h^ nb_s‖ff ^lcp_ j_ijf_ ni nb_ _h^ i` nb_ qilf^ | and they’ll drive people to the end of the world
p216 | [hs\i^s‖m b[h^m | anybody’s hands
p216 | io gomn ecff j_ijf_ nb[n mn[h^ ch | ou must kill people that stand in
p216 | sio mbiof^h‖n nbche ecffcha ^cmm_hn_lm cm qliha | you shouldn’t think killing dissenters is wrong
p216 | lihah_mm ^i_mh‖n _hn_l chni nb_ g[nn_l | rongness doesn’t enter into the matter
p216 | n gomn \_ | t must be
p217 | domn mcffs | just silly
p217 | _[]_ cmh‖n _p_h [ ao[l[hn__ | eace isn’t even a guarantee
p217 | n‖m [h c^_[f | t’s an ideal
p217 | om_ nb_ _h^ ni domnc`s nb_ g_[hm | use the end to justify the means
p217 | []bc[p_ffc‖m | achiavelli’s
p218 | ‗ | “
p218 | cabn g[e_m lcabn‘ cm [hinb_l jlip_l\ | ight makes right” is another proverb
p218 | ‖ff \_ []]om_^ i` jli`_mmcha \on ^ih‖n | ’ll be accused of professing but don’t
p218 | \_][om_ | because
p218 | ^ih‖n \_fc_p_ ch lcabn il | don’t believe in right or
p218 | gcabn cmh‖n [fq[sm h_]_mm[ls ni ^i nb[n | might isn’t always necessary to do that
p218 | n ^i_mh‖n g_[h nb_s []no[ffs | t doesn’t mean they actually
p218 | \_ jl_mmolcha sio ni mo\gcn | be pressuring you to submit
p218 | cn ^i_mh‖n g_[h nb[n sio qcff | it doesn’t mean that you will
p218 | i biq cm gcabn g[echa lcabn | o how is might making right
p218 | n ^i_mh‖n | t doesn’t
p218 | n | t
p218 | sio‖l_ [`n_l | you’re after
p218 | hin lcabnh_mm | not rightness
p219 | [laocha ip_l nb_ ]ifil [ q[ff cm j[chn_^ | arguing over the color a wall is painted
p219 | m[s cn‖m j[chn_^ l_^ | say it’s painted red
p219 | mb_ m[sm cn‖m j[chn_^ il[ha_ | she says it’s painted orange
p219 | bi_p_l | hoever
p219 | il i` nb_ j[chn ^i_mh‖n ]b[ha_ qb_h nb_ | or of the paint doesn’t change when the
p219 | i lcabn [h^ qliha ^ih‖n _hn_l chni nb_ g[nn_l | o right and wrong don’t enter into the matter
p219 | nb_ q[ff | the wall
p219 | ` mb_ m[sm cn‖m l_^ | f she says it’s red
p219 | nb_h nbcm | then this
p219 | fce_qcm_ | likewise
p219 | c` | if
p219 | [l_h m[sm cn‖m il[ha_ cn jonm jl_mmol_ ih g_ | aren says it’s orange it puts pressure on me
p219 | on cn‖m hin [m mcgjf_ [m nb[n | ut it’s not as simple as that
p219 | ` | f
p219 | [l_h m[sm cn‖m | aren says it’s
p219 | b_l_ | here
p219 | n‖m domn g_ [h^ gs ]ifil m[gjf_ [a[chmn nqi | t’s just me and my color sample against two
p220 | []]_jn[\f_ | acceptable
p220 | \on cn‖m hin nb_ ihfs g_[hm | but it’s not the only means
p220 | h^ cn mncff | nd it still
p220 | mig_nbcha qliha qcnb ‗gcabn g[e_m lcabn‘ cm | something wrong with “might makes right” is
p220 | ^i_mh‖n `cn q_ff qcnb nb_ qil^ | doesn’t fit well with the word
p220 | i` nb_ j[chn ih nb_ q[ff | of the paint on the wall
p220 | \on | but
p220 | ‖g hin ][ffcha ch [hs nbcl^ | ’m not calling in any third
p220 | jichn | point
p220 | m | s
p220 | m[c^ | said
p220 | ^ih‖n \_fc_p_ ch lcabn [h^ qliha | don’t believe in right and wrong
p220 | ^ih‖n \_fc_p_ ch [hsnbcha cggon[\f_ | don’t believe in anything immutable
p220 | p_h nb_ f[qm | ven the laws
p221 | nl_h^m [l_ [ff q_ b[p_ | trends are all we have
p221 | cn‖m | it’s
p221 | qb_h | when
p221 | m[s cn | say it
p221 | ‖g [nn_gjncha ni a_n [ f_a oj ch [h | ’m attempting to get a leg up in an
p221 | mc^_ i` nbcham | side of things
p221 | [h^ mi [jj_[l lcabn | and so appear right
p221 | n‖m [h _mm_hnc[f | t’s an essential
p222 | qbcf_ mogg[lctcha nb_cl ijjih_hn‖m | while summarizing their opponent’s
p222 | mcgjfc`c][ncih | simplification
p222 | [h^ cn‖m mo]b [ `ch_ fch_ | and it’s such a fine line
p222 | ih‖n ^i nbcm \s ]b[hacha nb_ n_rn | on’t do this by changing the text
p222 | \on \s | but by
p223 | _r[gjf_ | example
p223 | ‗ | “
p223 | \_[n gs | beat my
p223 | qc`_ | wife
p223 | ‘ | ”
p223 | b_h | hen
p223 | m[s nb[n | say that
p223 | cn ]iof^ | it could
p223 | jf[s_^ [ a[g_ [h^ | played a game and
p223 | qih | won
p223 | ` | f
p223 | m[s | say
p223 | ‗ | “
p223 | \_[n gs qc`_ [n ]b_mm | beat my wife at chess
p223 | ‘ cn‖m [ fcnnf_ b[l^_l ni chn_ljl_n nb[n [m [h | ” it’s a little harder to interpret that as an
p223 | cm mbiln `il ‗]b_mm ]fo\ | is short for “chess club
p223 | ‘ nb_h | ” then
p223 | cn‖m [ jf[]_ ehiqh `il qb_l_ a[g_m [l_ jf[s_^ | it’s a place known for where games are played
p223 | ]ihnl[mnlo]n [h [laog_hn sio ^cm[al__ qcnb il ^ih‖n | contrastruct an argument you disagree with or don’t
p224 | ehiqh ]ihn_rn b[p_h‖n ]b[ha_^ | known context haven’t changed
p224 | ihfs nb_ [g\caoiom | only the ambiguous
p224 | n[]nc]m | tactics
p224 | \_][om_ sio‖ff h__^ ni b[p_ [ff nbcm qile_^ | because you’ll need to have all this worked
p224 | g[chn[ch siol jimnol_ [m [ j_lmih qbi ^i_mh‖n | maintain your posture as a person who doesn’t
p224 | l_]iahct_ qb_h nb_s ^ih‖n ^cm[al__ | recognize when they don’t disagree
p224 | \on mcgjfs b[p_ | but simply have
p225 | l_[mihcha \_bch^ nb_g | reasoning behind them
p225 | nb_s qiof^h‖n \_ m_gch[f | they wouldn’t be seminal
p225 | [h^ sio‖^ \_ [\f_ ni ]ihnl[mnlo]n nb_g | and you’d be able to contrastruct them
p225 | b_m_ ]il_ | hese core
p226 | ha_ siol ijjih_hn‖m gch^ [\ion nb_g | nge your opponent’s mind about them
p226 | io jli\[\fs qih‖n a_n nb_g ni `__f [hs mb[g_ `il | ou probably won’t get them to feel any shame for
p226 | ‗_p_ls\i^s _fm_‘ [l_ fce_fs ni bif^ mcgcf[l ]il_ p[fo_m | “everybody else” are likely to hold similar core values
p226 | _‖l_ [ff bog[h [`n_l [ff | e’re all human after all
p226 | hsih_ sio‖l_ | nyone you’re
p226 | m[g_ ]ofnol_ [m nb_ [o^c_h]_ [h^ ‗_p_ls\i^s _fm_ | same culture as the audience and “everybody else
p226 | ‘ | ”
p226 | j_ijf_‖m ]il_ p[fo_m | people’s core values
p226 | n ^i_mh‖n g[nn_l biq lcabn sio [l_ | t doesn’t matter how right you are
p226 | c` sio ^ih‖n q[hn [h [hals gi\ ]b[mcha sio qcnb | if you don’t want an angry mob chasing you with
p227 | [ hiim_ | a noose
p227 | sio qih‖n jl_mm nb_ cmmo_ [h^ sio‖ff f_n nb_cl | you won’t press the issue and you’ll let their
p227 | _ p[fo_m \_ | e values be
p227 | n‖m hin siol \ca | t’s not your big
p227 | ]ihpc]ncihm qcff \_ mi mnliha nb[n sio ]iof^h‖n e__j | convictions will be so strong that you couldn’t keep
p227 | ^ | d
p227 | ‖p_ ^ih_ nbcm [ | ’ve done this a
p228 | ]ihnl[mnlo]ncha nb_ | contrastructing the
p228 | blcmnc[h‖m [laog_hn | hristian’s argument
p228 | [lao_ | argue
p228 | nb_s q_l_ ^_`_h^cha | they were defending
p228 | n‖m mfiq m[\in[a_ | t’s slow sabotage
p228 | \on cn | but it
p229 | sio jim_ c` cn ^i_mh‖n `__f fce_ sio‖l_ ^o\ciomfs nlscha | you pose if it doesn’t feel like you’re dubiously trying
p229 | nbcham fce_ | things like
p229 | ‗ | “
p229 | ^ih‖n a_n qbs | don’t get why
p229 | ‘ [h^ ‗ | ” and “
p229 | ‖g ech^[ mnojc^ qcnb mno`` fce_ nbcm | ’m kinda stupid with stuff like this
p229 | mi ][h sio q[fe g_ nblioab cn fce_ | so can you walk me through it like
p229 | ‖g `cp_ | ’m five
p229 | ‘ | ”
p229 | on ih | ut on
p229 | ‖l_ ch [ jimcncih i` [onbilcns | ’re in a position of authority
p229 | n | t
p229 | ch ]ihnl[mnlo]ncih | in contrastruction
p229 | nb_s‖ff ]ihnl[^c]n nb_gm_fp_m il m[s mig_nbcha mnojc^ | they’ll contradict themselves or say something stupid
p229 | b_h sio‖ff jioh]_ ih cn | hen you’ll pounce on it
p229 | [n | at
p229 | aliqcha chni [onbilcns [h^ ^igch[ncih | growing into authority and domination
p229 | _ijf_ ][h‖n | eople can’t
p230 | n_ffcha sio nb[n nb_s‖l_ l_[ffs mnliha | telling you that they’re really strong
p230 | hmn_[^ i` | nstead of
p230 | ec^ nb[n ^_g[h^m [ jcaas\[]e lc^_ | kid that demands a piggyback ride
p230 | b_s qih‖n f[mn | hey won’t last
p230 | ^i_mh‖n f_[p_ sio [al__cha qcnb nb_g | doesn’t leave you agreeing with them
p230 | f_nm sio ehiq | lets you know
p230 | [laog_hn | argument
p230 | nb_s‖ff aliq q_[ls i` sio | they’ll grow weary of you
p230 | i sio‖ff h__^ | o you’ll need
p230 | ` cn‖m hin | f it’s not
p231 | mig_ih_ | someone
p231 | cn‖m siol qil^ [a[chmn nb_clm | it’s your word against theirs
p231 | i a[ch [hs | o gain any
p231 | iqh ]ihnl[mnlo]ncih | own contrastruction
p231 | \_][om_ nb_s‖l_ fce_fs ni hin | because they’re likely to not
p232 | mig_ih_ `il [h [laog_hn nb_s ^c^h‖n | someone for an argument they didn’t
p232 | ^_n[cfm i` qbs cn‖m ][ff_^ [ mnl[qg[h [l_ mncff oh]f_[l ni g_ | details of why it’s called a strawman are still unclear to me
p232 | ig_ m[s cn‖m fce_ | ome say it’s like
p232 | siol ijjih_hn | your opponent
p232 | nb_lm m[s cn‖m fce_ [ | thers say it’s like a
p232 | gcm]b[l[]n_lct_ [h [laog_hn | mischaracterize an argument
p232 | mi sio‖l_ fce_ nb_ | so you’re like the
p232 | ijjih_hn [h^ ni siol [o^c_h]_ | opponent and to your audience
p232 | h^ | nd
p232 | ‖ff [^^ | ’ll add
p232 | nb[n cm | that is
p233 | qb_nb_l sio g_[hn ni ^i cn il hin | whether you meant to do it or not
p233 | b[n ^i_mh‖n g_[h ^ih‖n ^i cn | hat doesn’t mean don’t do it
p233 | ^ih‖n \os chni nb_ b | don’t buy into the h
p233 | m[c^ | said
p233 | ‗ | “
p233 | _‖ff m__ | e’ll see
p233 | \on | but
p233 | h__^ sio ni \_ aii^ qbcf_ | need you to be good while
p233 | ‖g mbijjcha | ’m shopping
p233 | ‘ | ”
p233 | i | o
p233 | q[m p_ls | was very
p233 | p_ls aii^ | very good
p233 | _n qb_h cn | et when it
p233 | [me_^ | asked
p233 | ‗ | “
p233 | l_ q_ aicha ni a_n mig_ ][h^s hiq | re we going to get some candy now
p233 | ‘ | ”
p233 | ‗ | “
p233 | i | o
p233 | hin nbcm ncg_ | not this time
p233 | ‘ | ”
p234 | ‗ | “
p234 | on sio m[c^ c` | ut you said if
p234 | q[m aii^ | was good
p234 | ]iof^ a_n mig_ ][h^s | could get some candy
p234 | ‘ | ”
p234 | b[p_ l_mjih^_^ | have responded
p234 | \on cn‖m chn_l_mncha ni hin_ nb[n mb_ ^c^ hin m[s | but it’s interesting to note that she did not say
p234 | ‗ | “
p234 | b[n‖m [ mnl[qg[h | hat’s a strawman
p234 | m[c^ c` sio‖l_ aii^ q_ qcff m__ | said if you’re good we will see
p234 | hin c` sio‖l_ aii^ q_ | not if you’re good we
p234 | ‘ | ”
p234 | h `[]n | n fact
p234 | nb_l_ | there
p234 | ‗ | “
p234 | i | o
p234 | m[c^ q_‖ff m__ | said we’ll see
p234 | _ ^ih‖n b[p_ nb_ gih_s lcabn hiq | e don’t have the money right now
p234 | ‘ | ”
p234 | bs mbiof^ cn \_ [h | hy should it be an
p234 | b_ _r[]n l_`_l_h]_m \_bch^ [ j_lmih‖m qil^m | he exact references behind a person’s words
p234 | _l_h]cha msmn_g | erencing system
p234 | cn‖m [ niif `il oncfctcha _[]b inb_l | it’s a tool for utilizing each other
p235 | [hsih_ g[e_m \_][om_ q_ ][h‖n ehiq qb[n‖m aicha ih ch nb_cl gch^m | anyone makes because we can’t know what’s going on in their minds
p235 | n‖m ch fcabn i` nbcm nb[n q_ | t’s in light of this that we
p235 | f[hao[a_ ][h‖n \_ [ msmn_g i` l_`_l_h]_ | language can’t be a system of reference
p235 | \_][om_ cn ]iof^h‖n [lcm_ [m ih_ ch [hs h[nol[f q[s | because it couldn’t arise as one in any natural way
p235 | mig_ih_‖m [laog_hn cm mogg[lct_^ il l_mn[n_^ | someone’s argument is summarized or restated
p235 | cn‖m | it’s
p235 | qbs ^i_m [hsih_ m[s nb[n cn‖m [ mnl[qg[h | why does anyone say that it’s a strawman
p235 | n‖m l_^oh^[hn ni m[s mi | t’s redundant to say so
p235 | mch]_ cn‖m [ acp_h | since it’s a given
p235 | b_ [hmq_l | he answer
p235 | nb[n sio ^c^h‖n oh^_lmn[h^ nb_g [h^ nb[n‖m qbs sio g[^_ [ mnl[qg[h | that you didn’t understand them and that’s why you made a strawman
p235 | cn‖m oj ni nb_g ni g[e_ | it’s up to them to make
p235 | ch nb_ h_a[ncp_ nbioabnm nb_s‖p_ \lioabn ojih sio | in the negative thoughts they’ve brought upon you
p235 | nb[n‖m nb_ jimmc\cfcns nb[n q_‖l_ ihfs mojjim_^ ni ][ff | that’s the possibility that we’re only supposed to call
p236 | ‗ | “
p236 | nl[qg[h | trawman
p236 | ‘ qb_h q_ nbche nb_ j_lmih cm ^icha cn chn_hncih[ffs | ” when we think the person is doing it intentionally
p236 | s l_mjihm_ cm | y response is
p236 | lip_ cn | rove it
p236 | _‖p_ [fl_[^s _mn[\fcmb_^ nb[n q_ ][h‖n ehiq qb[n‖m aicha ih chmc^_ [hsih_ _fm_‖m gch^ | e’ve already established that we can’t know what’s going on inside anyone else’s mind
p236 | lipcha cn cm | roving it is
p236 | mch]_ nb_s‖l_ qcffcha ni ai jf[]_m sio [l_ hin | since they’re willing to go places you are not
p236 | ^i nbcham [h^ ]iggcn ]lcg_m nb[n sio [l_ hin | do things and commit crimes that you are not
p236 | io‖l_ ch | ou’re in
p236 | ehiqh \_`il_b[h^ | known beforehand
p236 | [h^ c` sio ]iof^h‖n ehiq | and if you couldn’t know
p236 | sio ^_`chcn_fs mbiof^h‖n ]ihncho_ \_][om_ hiq sio ehiq nb_s ^ih‖n ][l_ [\ion qchhcha \s siol lof_m | you definitely shouldn’t continue because now you know they don’t care about winning by your rules
p236 | on sio ^ih‖n ehiq nb_s ^c^ cn chn_hncih[ffs | ut you don’t know they did it intentionally
p236 | sio‖l_ mncff [n | you’re still at
p236 | ^ c` mig_ih_ ^c^h‖n oh^_lmn[h^ | d if someone didn’t understand
p236 | sio | you
p237 | siolm_f` | yourself
p237 | io qih‖n mo]]__^ qcnbch [ mchaf_ [laog_hn | ou won’t succeed within a single argument
p237 | [h^ sio jli\[\fs qih‖ | and you probably won’
p237 | on sio ^ih‖n h__^ ni ][ff siol ijjih_hn ih [ | ut you don’t need to call your opponent on a
p237 | [h^ ^_gihmnl[n_ biq cn ^i_mh‖n fch_ oj qcnb qb[n | and demonstrate how it doesn’t line up with what
p237 | ni mbiq nb[n sio ^c^h‖n m[s qb[n siol ijjih_hn m[sm sio m[c^ | to show that you didn’t say what your opponent says you said
p237 | bcm cm qb[n sio‖^ \_ `il]_^ ni ^i c` sio | his is what you’d be forced to do if you
p238 | [o^c_h]_ cmh‖n mnojc^ | audience isn’t stupid
p238 | b_s‖ff a_n cn | hey’ll get it
p238 | h^ nb_s‖ff nbche | nd they’ll think
p238 | sio ^c^h‖n ][ff [ mnl[qg[h qbcf_ siol ijjih_hn ^c^ | you didn’t call a strawman while your opponent did
p238 | qbc]b q_‖p_ n[fe_^ [\ion [fl_[^s [h^ cm p_ls | which we’ve talked about already and is very
p238 | nb[n cn‖m ie[s ni g[e_ [ mnl[qg[h [m fiha [m q_ ^ih‖n ][ff cn nb[n | that it’s okay to make a strawman as long as we don’t call it that
p238 | q | w
p239 | ‖m | ’s
p239 | [h^ qb_h [h^ biq cn‖m om_^ | and when and how it’s used
p239 | ^c^ hin l_[^ ‗ | did not read “
p239 | bcm cm biq | his is how
p239 | lonb mbiof^ \_ | ruth should be
p239 | \on i`n_h cmh‖n `il mig_ j_ijf_ | but often isn’t for some people
p239 | ‘ | ”
p239 | l_[^ | read
p239 | ‗ | “
p239 | ch | in
p239 | hafcmb | nglish
p239 | [h^ nb[n‖m nb_ ihfs | and that’s the only
p239 | [\ion nlonb | about truth
p239 | ‘ | ”
p239 | ^c^ hin l_[^ | did not read
p239 | ‗ | “
p239 | bcm cm qb[n g[e_m mig_nbcha nlo_ | his is what makes something true
p239 | ‘ \on ‗ | ” but “
p239 | bcm cm qb_h | his is when
p240 | j_ijf_ ][ff mig_nbcha nlo_ | people call something true
p240 | ‘ | ”
p240 | ^_[fcmnc] \iiem ih | dealistic books on
p240 | fh_l[\f_ | lnerable
p240 | i q_‖ff n[e_ [ fiie [n mig_ gil_ i` nb_m_ ‗lof_m i` fiac]‘ ni \_ | o we’ll take a look at some more of these “rules of logic” to be
p241 | ‗ | “
p241 | b[n‖m hin fiac][f | hat’s not logical
p241 | ‘  ‗ | ”  “
p241 | iac] n_ffm om ni ^i nbcm | ogic tells us to do this
p241 | ‘ | ”
p241 | h^ mi ih | nd so on
p241 | _ om_ nb_ qil^ nb_ | e use the word the
p241 | ih nb_ fch_ `il nbcm jifc]cha | on the line for this policing
p241 | [h^ sio‖ff fim_ cn c` sio ^ih‖n jifc]_ q_ff | and you’ll lose it if you don’t police well
p241 | sio ^ih‖n a_n [ \fo_ ohc`ilg [h^ | you don’t get a blue uniform and
p241 | q_ff | well
p241 | sio‖l_ domn [ h_l^ | you’re just a nerd
p241 | h^ domn ch ][m_ sio [l_ [ h_l^ | nd just in case you are a nerd
p241 | ‖ff jon cn fce_ nbcm | ’ll put it like this
p241 | cn‖m nb_ | it’s the
p241 | igof[hm nb[n mbiof^ fcp_ fiha [h^ jlimj_l | omulans that should live long and prosper
p241 | hs if‖ g[]bch_ ][h \_ fiac][f | ny ol’ machine can be logical
p241 | b_l_‖m mig_nbcha ila[hc] | here’s something organic
p241 | cffiac][f | illogical
p241 | n gcabn \_ [\f_ ni | t might be able to
p241 | \on cn‖ff \_ cffiac][f | but it’ll be illogical
p242 | \_ach | begin
p242 | n cm ihfs [jjfc_^ ni qb[n‖m [fl_[^s nb_l_ | t is only applied to what’s already there
p242 | n | t
p242 | sio‖p_ [fl_[^s m[c^ mig_nbc | you’ve already said somethi
p242 | sio‖l_ ch nb_ gc^^f_ i` [h [laog_hn | you’re in the middle of an argument
p242 | sio‖l_ b[l^fs ch | you’re hardly in
p242 | ‗ | “
p242 | ‖p_ b_[l^ j_ijf_ ][ff nbch | ’ve heard people call thin
p242 | \_`il_ | before
p242 | [h^ cn ^c^h‖n j_lmo[^_ g_ | and it didn’t persuade me
p242 | ‘ | ”
p242 | b[n‖m jl_]cm_fs nb_ jichn | hat’s precisely the point
p242 | n ^i_mh‖n qile | t doesn’t work
p242 | n‖m ]b_[j \_][om_ nb_ | t’s cheap because the
p243 | ni nb_g | to them
p243 | n‖m | t’s
p243 | _f_g_hn[ls | elementary
p243 | fce_ [ jlii` oncfctcha | like a proof utilizing
p243 | _ | e
p243 | ila[h‖m lof_ ch jl_jimcncih[f hin[ncih | organ’s rule in prepositional notation
p243 | [h^ nb_s‖ff acp_ sio [ \f[he | and they’ll give you a blank
p243 | g_ | me
p243 | ‖p_ | ’ve
p243 | nlc_^ ni ][mb [ \f[he fiie [n nb_ \[he | tried to cash a blank look at the bank
p243 | n‖m qilnbf_mm | t’s worthless
p243 | [h^ nb_l_`il_ p_ls ]b_[j | and therefore very cheap
p243 | h^ | nd
p243 | ^ih‖n om_ | don’t use
p243 | `iffiq_lm ni a_n nb_ \[ff liffcha | followers to get the ball rolling
p243 | b_s‖l_ c^cinm [h^ | hey’re idiots and
p243 | ][h‖n l_fs ih nb_g ni mojjiln g_ nb_ q[s | can’t rely on them to support me the way
p243 | q[hn ni | want to
p243 | ech^m i` m_hn_h]_m | kinds of sentences
p243 | n‖m hinbcha gil_ nb[h nb[n | t’s nothing more than that
p243 | n‖m | t’s
p244 | nb[n | that
p244 | i^ cm il cm hin fiac][f | od is or is not logical
p244 | sio‖l_ hin domn ]b_[j | you’re not just cheap
p244 | sio‖l_ qliha | you’re wrong
p244 | io‖l_ gcmomcha | ou’re misusing
p244 | h^ mj_[echa i` nb_ f[qm i` fiac] | nd speaking of the laws of logic
p244 | nb_s‖l_ hin | they’re not
p244 | ]biim_ [l_h‖n h_]_mm[lcfs nb_ | choose aren’t necessarily the
p245 | ` ]iolm_ | f course
p245 | c` sio‖l_ | if you’re
p245 | sio qih‖n b[p_ nb_ ijjilnohcns ni ][ff mig_nbcha cffiac][f | you won’t have the opportunity to call something illogical
p245 | on c` sio ][h‖n jf[s \s mig_ih_ _fm_‖m | ut if you can’t play by someone else’s
p245 | i` mno``s if^ g_h qbi ^ih‖n ehiq [ fc]e [\ion | of stuffy old men who don’t know a lick about
p245 | [m [hs ech^ i` `ilg[fct[ncih i` f[hao[a_ | as any kind of formalization of language
p245 | ‖ff acp_ sio | ’ll give you
p245 | ‗ | “
p245 | b_ m[h^qc]b q[m `iol gihnbm if^ | he sandwich was four months old
p245 | \on | but
p245 | [n_ cn [hsq[s | ate it anyway
p245 | ‘ | ”
p245 | _‖ff f_n | e’ll let
p245 | mn[h^ `il ‗ | stand for “
p245 | b_ m[h^qc]b q[m `iol gihnbm if^ | he sandwich was four months old
p245 | ‘ [h^ q_‖ff g[e_ | ” and we’ll make
p245 | mn[h^ `il ‗ | stand for “
p245 | [n_ cn [hsq[s | ate it anyway
p245 | ‘ | ”
p245 | b_h `ilg[fctcha nb[n | hen formalizing that
p245 | b[n‖m lcabn | hat’s right
p245 | []]il^cha ni fiac] | according to logic
p245 | [l_ nb_ m[g_ nbcha | are the same thing
p245 | i cn‖m | o it’s
p245 | fcn_l[ffs g_[hm | literally means
p245 | ‗ | “
p245 | b_ m[h^qc]b q[m `iol gihnbm if^ | he sandwich was four months old
p246 | [h^ | and
p246 | [n_ cn [hsq[s | ate it anyway
p246 | ‘ | ”
p246 | ` sio nbche [\ion cn nbcm q[s | f you think about it this way
p246 | ‗ | “
p246 | [n_ | ate
p246 | if^ | old
p246 | ‘ | ”
p246 | ` sio cahil_ clihs [h^ moljlcm_ [h^ cgjfc][ncih | f you ignore irony and surprise and implication
p246 | alimm ip_la_h_l[fct[ncih | gross overgeneralization
p246 | n‖m nb_ h[nol_ i` fiac] ni | t’s the nature of logic to
p246 | ‖ff acp_ sio [hinb_l _r[gjf_ | ’ll give you another example
p246 | bche [\ion | hink about
p246 | io gcabn `ch^ [ m_hn_h]_ fce_ | ou might find a sentence like
p246 | ‗ | “
p246 | n‖m | t’s
p246 | fce_ b_l | like her
p246 | domn b[n_ b_l | just hate her
p246 | ‘ | ”
p246 | iac]‖m lof_m | ogic’s rules
p246 | m_hn_h]_ ni ‗ | sentence to “
p246 | n‖m nb[n | t’s that
p246 | ^i fce_ b_l | do like her
p246 | domn b[n_ b_l | just hate her
p246 | ‘ | ”
p246 | l | r
p246 | cn ni | it to
p246 | ‗ | “
p246 | fce_ b_l | like her
p246 | domn b[n_ b_l | just hate her
p246 | ‘ | ”
p246 | ff ho[h]_ cm fimn | ll nuance is lost
p246 | ff | ll
p247 | m[g_ m_hn_h]_ | same sentence
p247 | cn ^i_mh‖n g_[h nb_ m[g_ nbcha | it doesn’t mean the same thing
p247 | [h^ | and
p247 | i cn ]ig_m ^iqh ni nbcm | o it comes down to this
p247 | io ^ih‖n b[p_ nb_ | ou don’t have the
p247 | ni jifc]_ j_ijf_‖m fiac] | to police people’s logic
p247 | sio‖l_ hin ^_[fcha qcnb []no[f fiac] | you’re not dealing with actual logic
p247 | domn [ qil^ nb[n | just a word that
p247 | sio [l_ ^_[fcha qcnb l_[f fiac] | you are dealing with real logic
p247 | sio‖l_ [mmogcha cn ^i_m gil_ nb[h aoc^_ sio nblioab qb[n_p_l sio‖l_ [mmogcha cm nlo_ | you’re assuming it does more than guide you through whatever you’re assuming is true
p247 | ` sio‖l_ ^icha []no[f fiac] | f you’re doing actual logic
p247 | sio‖l_ | you’re
p247 | _ qb[n‖m []no[ffs aicha ih qb_h q_ mj_[e | e what’s actually going on when we speak
p247 | n‖m [ a[g_ | t’s a game
p247 | in [ \[^a_ | ot a badge
p248 | c^_hncns | identity
p248 | ‗ | “
p248 | nbcha cm cnm_f` | thing is itself
p248 | ‘  ‗ | ”  “
p248 | ‘ | ”
p248 | ih‖n sio \_fc_p_ [ qil^ i` cn | on’t you believe a word of it
p248 | ‖g aicha ni acp_ | ’m going to give
p248 | [mmol_^ | assured
p248 | cn‖m hin ni ^_fch_[n_ sio | it’s not to delineate you
p248 | domn nb_ j_ijf_ sio‖ff _h]iohn_l nb[n | just the people you’ll encounter that
p248 | bche i` [ j_lmih‖m h[g_ ch [ m_hn_h]_ | hink of a person’s name in a sentence
p248 | ‗ | “
p248 | i_ cm [ jfog\_l | oe is a plumber
p248 | ‘ | ”
p248 | i_ | oe
p248 | nb_ mo\d_]n | the subject
p248 | cm [ mchaf_ c^_hncns | is a single identity
p248 | cmh‖n qb[n | isn’t what
p248 | i_ cm | oe is
p248 | \on cn‖m [ | but it’s a
p248 | cm | is
p248 | i_ | oe
p248 | b[n ^i_mh‖n b_fj om ehiq qb[n ni ^i qcnb | hat doesn’t help us know what to do with
p248 | i_ [n [ff | oe at all
p248 | cn‖m domn | it’s just
p248 | i_‖m | oe’s
p249 | g_[hchaf_mm | meaningless
p249 | _ ][h‖n ehiq biq ni om_ cn | e can’t know how to use it
p249 | n‖m fce_ c` | t’s like if
p249 | om | us
p249 | ‗ | “
p249 | j[qh gip_m fce_ [ j[qh | pawn moves like a pawn
p249 | ‘ | ”
p249 | _ mncff ehiq hinbcha | e still know nothing
p249 | bcm cm [ f[q i` fiac] | his is a law of logic
p249 | ‗ | “
p249 | nbcha cm cnm_f` | thing is itself
p249 | ‘ | ”
p249 | h^ fiac] cm [ a[g_ | nd logic is a game
p249 | fce_ ]b_mm | like chess
p249 | s_n sio‖ff h_p_l `ch^ [ lof_\iie `il ]b_mm nb[n qcff m[s | yet you’ll never find a rulebook for chess that will say
p249 | ‗ | “
p249 | j[qh gip_m fce_ [ j[qh | pawn moves like a pawn
p249 | ‘ | ”
p249 | i | o
p249 | [ l | a r
p249 | gip_m `ilq[l^ ih_ mko[l_ [n [ ncg_ | moves forward one square at a time
p249 | ohf_mm cn‖m nb_ j[qh‖m `clmn ncg_ gipcha | unless it’s the pawn’s first time moving
p249 | qb_h cn ][h gip_ nqi | when it can move two
p249 | ijjih_hn‖m _h^ i` nb_ \i[l^ | opponent’s end of the board
p249 | cn g[s \_ nl[^_^ `il [ | it may be traded for a
p250 | ‖ ‗ | ’ “
p250 | nbche‘ ch nb[n l_a[l^ | think” in that regard
p250 | n cm hi | t is no
p250 | b_l_‖m hi ionlcabn q[s i` m[scha qbs nb_s‖l_ qliha | here’s no outright way of saying why they’re wrong
p250 | mi mn[ln \s jl_n_h^cha nb_s‖l_ lcabn | so start by pretending they’re right
p250 | bche \[]e ni | hink back to
p250 | i_ nb_ | oe the
p250 | h[g_ | name
p250 | \on hin nb_ qbif_ i` | but not the whole of
p250 | i_ | oe
p250 | _ [mmog_ nb_l_‖m | e assume there’s
p250 | il _fm_ nb_l_‖^ \_ hi l_[mih ni nls ni l_f[n_ nb_g ch [ | or else there’d be no reason to try to relate them in a
p250 | b_ q[s q_ [l_ nif^ ni oh^_lmn[h^ ‗ | he way we are told to understand “
p250 | i_ cm | oe is
p250 | i_‘ \s | oe” by
p251 | __cha [m nb[n‖m nb_ ][m_ | eeing as that’s the case
p251 | ‖ff acp_ sio | ’ll give you
p251 | ][ffcha ][l^ i` [onbilcns | calling card of authority
p251 | n cm nb_ \_ff ni nb_ ^ia‖m | t is the bell to the dog’s
p251 | nb[n c^_hncns | that identity
p251 | il _r[gjf_ | or example
p251 | ni nbcm ^[s | to this day
p251 | ][h‖n b_[l nb_ | can’t hear the
p251 | [\ion gs j[l_hnm | about my parents
p251 | b_s‖l_ hin nb_ m[g_ j_ijf_ | hey’re not the same people
p252 | b_ m[g_ ai_m `il | he same goes for
p252 | fpcm | lvis
p252 | ][h‖n b_[l | can’t hear
p252 | ‗nb[n | “that
p252 | fpcm aos | lvis guy
p252 | ‘ | ”
p252 | \_ ‗nb[n | be “that
p252 | c]b[l^ | ichard
p252 | [qechm aos | awkins guy
p252 | ‘ | ”
p252 | p_lsnbcha | verything
p252 | cg m[sm | im says
p252 | [m q_ff | as well
p252 | _p_h ni nb_ jlip_l\c[f ‗_p_ls\i^s _fm_ | even to the proverbial “everybody else
p252 | ‘ | ”
p252 | n cm | t is
p252 | i` ]iolm_ c` nb_s ^ih‖n m__g ni ^cm[al__ | of course if they don’t seem to disagree
p252 | i | o
p253 | ohf_mm sio‖l_ n_ffcha [ | unless you’re telling a
p253 | ^cmjimcncih | disposition
p253 | _‖ff | e’ll
p253 | q[s nb[n f_[p_m j_ijf_ `__fcha nb_s [fih_ ‗a_n cn | way that leaves people feeling they alone “get it
p253 | ‘ il | ” or
p254 | ]b[l[]n_lcmnc]m | characteristics
p254 | il _r[gjf_ | or example
p254 | c` sio‖l_ cgjfc]cnfs | if you’re implicitly
p254 | nii ^cl_]n | too direct
p254 | io gcabn nls | ou might try
p254 | ‗ | “
p254 | l_mc^_hn | resident
p254 | omb cm [ | ush is a
p254 | _pcf [m b_ m__m cn | evil as he sees it
p254 | ‘ | ”
p254 | ` q_‖l_ f_^ ni nbche i` qbi _fm_ | f we’re led to think of who else
p254 | hf_mm sio [l_ p_ls n[f_hn_^ | nless you are very talented
p254 | sio qih‖n \_ [\f_ | you won’t be able
p254 | `clmn c^_hncns‖m ]b[l[]n_lcmnc]m qcnb nb_ m_]ih^‖m ]b[l[]n_lcmnc]m | first identity’s characteristics with the second’s characteristics
p254 | qcnbion [hs h[g_m | without any names
p254 | n‖m nii p[ao_ | t’s too vague
p255 | g[h‖m ]b[l[]n_lcmnc]m | man’s characteristics
p255 | ‗ | “
p255 | ibhhs | ohnny
p255 | _jj cm [ gomc]c[h qbi []nm [m q_ff | epp is a musician who acts as well
p255 | ‘ il ‗ | ” or “
p255 | fpcm | lvis
p255 | l_mf_s q[m [h []nil qbi jf[s_^ gomc] [m q_ff | resley was an actor who played music as well
p255 | ‘ | ”
p255 | n qih‖n ]ihpch]_ [hs\i^s | t won’t convince anybody
p255 | [h^ mbiof^ | and should
p255 | ]b[l[]n_lct_ sio [m mig_ih_ qbi ][h‖n \_ nlomn_^ \_][om_ sio‖l_ b[mns | characterize you as someone who can’t be trusted because you’re hasty
p255 | b[n qiof^ \_ ^_nlcg_hn[f ni [hs [onbilcns sio b[p_ | hat would be detrimental to any authority you have
p255 | mi ^ih‖n ^i cn | so don’t do it
p255 | ih‖n | on’t
p255 | [m ih_ sioha qig[h ^c^ | as one young woman did
p255 | bif^ [ jc]nol_ i` | hold a picture of
p256 | ‗ | “
p256 | bs [l_ sio mojjilncha [ | hy are you supporting a
p256 | jifc]s | policy
p256 | bs [l_ sio mojjilncha cn | hy are you supporting it
p256 | ‘ | ”
p256 | [lh_s | arney
p256 | l[he‖m l_mjihm_ q[m [jjlijlc[n_ | rank’s response was appropriate
p256 | ‗ | “
p256 | n cm [ nlc\on_ ni n | t is a tribute to t
p256 | hihm_hm_ cm mi `l__fs jlij[a[n_^ | nonsense is so freely propagated
p256 | [‖[g | a’am
p256 | nlscha ni | trying to
p256 | cn | it
p256 | ‘ | ”
p256 | n‖m chn_l_mncha ni hin_ ch nb[n _r | t’s interesting to note in that ex
p256 | nb[n‖m nb_ f_mmih ni \_ f_[lh_^ [\ion _rjfc]cn [mmi]c[ncihm | that’s the lesson to be learned about explicit associations
p256 | nb_s‖l_ [ff lcabn [m fiha [m gimn i` nb_ | they’re all right as long as most of the
p257 | jimcncp_ c^_hncns [mmi]c[ncihm | positive identity associations
p257 | ih‖n \_ b[mns | on’t be hasty
p257 | m_h^ | send
p257 | h^ \s hiq | nd by now
p257 | mig_ i` sio [l_ nbchecha | some of you are thinking
p257 | ‗ | “
p257 | b[n q_ ][h [mmi]c[n_ c^_hncnc_m ^i_mh‖n h_a[n_ nb_ f[q i` c^_hncns | hat we can associate identities doesn’t negate the law of identity
p257 | _ ^ih‖n ]ih`om_ nb_ | e don’t confuse the
p257 | fpcm aos qcnb | lvis guy with
p257 | fpcm | lvis
p257 | l_mf_s bcgm_f` | resley himself
p257 | ‘ | ”
p257 | n‖m | t’s
p257 | h[g_^ | named
p257 | cm ]l_^cn_^ qcnb jf_hns i` nbcham b_ ^c^h‖n | is credited with plenty of things he didn’t
p258 | n_hm i` nbiom[h^m i` j_ijf_ qbi mq_[l \s | tens of thousands of people who swear by
p258 | [h^‖m | and’s
p258 | nb_g | them
p258 | ih‖n nbche domn i` h_qm ionf | on’t think just of news outl
p258 | b_m_ [l_h‖n mcgjfs ‗nb[n | hese aren’t simply “that
p258 | fpcm aos‘ [mmi]c[ncihm | lvis guy” associations
p258 | b_m_ [l_ ^iqhlcabn ‗nb[n cm | hese are downright “that is
p258 | fpcm | lvis
p258 | l_mf_s‘ [mmi]c[ncihm | resley” associations
p258 | l nb_l_‖m nb_ g[nn_l i` qb_h mig_ih_ cm | r there’s the matter of when someone is
p259 | ]bcf^l_h | children
p259 | il q[m b_ [ j_^ijbcf_ | or was he a pedophile
p259 | b_l_‖m b[l^fs | here’s hardly
p259 | g[s domn \_ nb_ ][m_ | may just be the case
p259 | b_ nlonb ^i_mh‖n g[nn_l | he truth doesn’t matter
p259 | c]b[_f | ichael
p259 | []emih‖m c^_hncns cm ql[jj_^ oj ch biq | ackson’s identity is wrapped up in how
p259 | bcha q_ ][h c^_hnc`s | hing we can identify
p259 | \_][om_ c^_hncns cmh‖n | because identity isn’t
p260 | [a[ch | again
p260 | [laog_hnm [l_h‖n [\ion nlonb | arguments aren’t about truth
p260 | b_s [l_h‖n | hey aren’t
p260 | inb_l aos | other guy
p260 | h^ c` sio ^ih‖n n_[l ^iqh nb_ inb_l aos | nd if you don’t tear down the other guy
p261 | b_m_ nbcham [l_ nb_ jcff[lm sio‖p_ \ocfn siol | hese things are the pillars you’ve built your
p261 | io‖l_ | ou’re
p261 | nojc^ | tupid
p261 | nb[n‖m [ff [hsih_ m[sm ch [h [laog_hn | that’s all anyone says in an argument
p261 | ch [ff nb_ | in all the
p261 | [laog_hnm | arguments
p261 | sio‖l_ mnojc^ gcabn g_[h sio‖l_ | you’re stupid might mean you’re
p262 | b_[^ cm oj ch nb_ ]fio^m chmn_[^ i` ‗^iqh b_l_ | head is up in the clouds instead of “down here
p262 | qb_l_ cn \_fiham | where it belongs
p262 | ‘ | ”
p262 | l nb_ nbcham sio m[s il ^i [l_ | r the things you say or do are
p262 | cgjfc]cn | implicit
p262 | ‗ | “
p262 | io‖l_ mnojc^‘ [l_ mcgjfs nb_ qil^m | ou’re stupid” are simply the words
p262 | ]bim_ | chose
p262 | q_ qiof^h‖n b[p_ c` inb_l qil^m q_l_ ]bim_h | we wouldn’t have if other words were chosen
p262 | nb_l_‖m [h [o^c_h]_ | there’s an audience
p262 | sio gomn ]ihmc^_l qbc]b i` sio b[m gil_ ]l_^c\cfcns qcnb nb_g | you must consider which of you has more credibility with them
p262 | io qih‖n | ou won’t
p263 | cm nbclmns `il \fii^ | is thirsty for blood
p263 | iq_p_l | owever
p263 | c` sio ^ih‖n nbche sio | if you don’t think you
p263 | [h^ sio‖ff fim_ ]l_^c\cfcns [h^ [onbilcns | and you’ll lose credibility and authority
p264 | c^_hncns | identity
p264 | [h^ nbche [\ion biq go]b qile sio‖l_ | and think about how much work you’re
p264 | il [laog_hnm | or arguments
p264 | n q[m ][ff_^ [h ‗[^ bigch_g `[ff[]s‘ ni chmofn mig_ih_ ch il^_l ni qch | t was called an “ad hominem fallacy” to insult someone in order to win
p265 | nb_ `[]nm [j[ln mi nb_s ^ih‖n qile nia_nb_l | the facts apart so they don’t work together
p265 | h^ sio | nd you
p265 | ^i_mh‖n g | doesn’t m
p266 | l h__^ ni \_ ^_\[n_^ [a[ch | r need to be debated again
p266 | b[n‖m [ qch sio ][h ]iohn ih | hat’s a win you can count on
p266 | bi_p_l ][g_ oj qcnb ‗[^ bigch_g `[ff[]s‘ jli\[\fs ain ][ff_^ [ jomms [ fin `il hin \_cha | hoever came up with “ad hominem fallacy” probably got called a pussy a lot for not being
p266 | sio ][h‖n ^i nb[n | you can’t do that
p266 | ^ih‖n ehiq qbs j_ijf_ fcmn_h_^ | don’t know why people listened
p266 | [laog_hnm \_][om_ nb_s‖l_ ]igjf_n_fs cll_f_p[hn [h^ | arguments because they’re completely irrelevant and
p266 | bcmnils ]bcg_^ ni nb_ nolh i` nb_ biol | history chimed to the turn of the hour
p266 | [h^ cn‖m hiq | and it’s now
p267 | gcabn hin fce_ sio `il cn | might not like you for it
p267 | ` ]iolm_ | f course
p267 | f_n‖m hin `iif iolm_fp_m | let’s not fool ourselves
p267 | io ^ih‖n chmofn j_ijf_ ni b_fj nb_g | ou don’t insult people to help them
p267 | nb[n‖m nb_ ihfs _r]om_ sio h__^ | that’s the only excuse you need
p267 | h^ cn‖m qcnb nb[n ch gch^ nb[n sio mbiof^ | nd it’s with that in mind that you should
p267 | mnojc^ | stupid
p267 | ` sio chmofn j_ijf_ nii i`n_h | f you insult people too often
p267 | cn‖m siol chmofnm | it’s your insults
p267 | n_lg [o^c_h]_ | term audience
p267 | cn ^i_mh‖n | it doesn’t
p268 | o g[s nbche | u may think
p268 | cn cm l[l_ nb[n sio‖ff _ha[a_ [h [laog_hn qb_l_ sio mbiof^h‖n _rjfc]cnfs chmofn | it is rare that you’ll engage an argument where you shouldn’t explicitly insult
p268 | mbiof^h‖n | shouldn’t
p268 | h__^ `il chmofnm | need for insults
p268 | [h^ nb_s‖ff ihfs ^cm]iol[a_ | and they’ll only discourage
p268 | \_ach chmofncha sio | begin insulting you
p268 | [h^ sio‖ff \_ [n [h cgj[mm_ | and you’ll be at an impasse
p268 | io | ou
p269 | b_h sio‖l_ ch [ mcno[ncih qb_l_ nb_ | hen you’re in a situation where the
p270 | ‗mniijcha ni nb_cl f_p_f | “stooping to their level
p270 | ‘ | ”
p270 | ` mi | f so
p270 | nb_ [o^c_h]_ qcff | the audience will
p270 | [h^ sio‖ff a[ch [onbilcns `il ^icha mi | and you’ll gain authority for doing so
p270 | acp_ sio [h [cl i` [onbilcns sio qiof^h‖n inb_lqcm_ | give you an air of authority you wouldn’t otherwise
p272 | e_jn ion i` ]f[mmliigm [h^ i`` j_^_mn[fm | kept out of classrooms and off pedestals
p272 | _‖l_ | e’re
p272 | _‖p_ | e’ve
p272 | b_h | hen
p272 | fiie [n biq q_‖l_ n_[]bcha iol ]bcf^l_h | look at how we’re teaching our children
p273 | bion bcmnils | hout history
p273 | b[p_h‖n b[^ [ pic]_ \_][om_ nb_s ]iof^h‖n qlcn_ | haven’t had a voice because they couldn’t write
p273 | cn_l[]s cm hiq | iteracy is now
p273 | sio | you
p273 | nb[n sio [l_h‖n [fl_[^s _k | that you aren’t already eq
p273 | _``_]ncp_ [laog_hnm | effective arguments
p273 | ` sio \_fc_p_ nb[n | f you believe that
p273 | sio‖l_ | you’re
p275 | ‖ | ’
~~~
