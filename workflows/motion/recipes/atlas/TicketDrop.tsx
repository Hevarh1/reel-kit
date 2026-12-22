/** The complete ticket-drop story assembled from the pieces, for any event, brand and language. 12.5 s. */
import React from 'react';
import {AbsoluteFill, Sequence, useVideoConfig} from 'remotion';
import {PALETTE} from './shared';
import {KineticWords, RiseWordmark} from './Type';
import {Checkout, RippleCheck, SeatSweep, SoldOutBurst} from './Scenes';
import {PaperStubs, TicketFan} from './Three';
import {BandWipe, CapsuleBurst, RippleHandoff} from './Transitions';

export type TicketDropProps = {
  brand?: string; event?: string; city?: string; date?: string; time?: string; currency?: string; price?: number;
  onSale?: string[]; soldOut?: string; soldLabel?: string; seats?: number; accent?: string;
};

export const TICKET_DROP_SECONDS = 12.5;

export const TicketDrop: React.FC<TicketDropProps> = ({
  brand = 'Northline', event = 'Afterhours', city = 'London', date = '24 Aug', time = '22:00', currency = '£', price = 45,
  onSale = ['On', 'sale.'], soldOut = 'Sold out.', soldLabel = 'Tickets sold', seats = 500, accent = PALETTE.accent,
}) => {
  const {fps} = useVideoConfig();
  const at = (s: number) => Math.round(s * fps);
  return <AbsoluteFill style={{background: PALETTE.paper}}>
    <Sequence durationInFrames={at(5.1)}>
      <RippleHandoff at={2.3} colors={['#ddd9ff', '#968dff', accent]}
        from={<AbsoluteFill>
          <TicketFan title={event} city={city} date={date} time={time} price={currency + price} colors={[accent, '#b6f247', '#ff7049']} />
        </AbsoluteFill>}
        to={<Checkout brand={brand} title={event} subtitle={`${city}  ·  ${date}`} currency={currency} price={price} accent={accent} />} />
    </Sequence>
    <Sequence from={at(1.0)} durationInFrames={at(1.3)}>
      <AbsoluteFill style={{transform: 'translate(-30%, 0)', mixBlendMode: 'multiply'}}>
        <KineticWords lines={onSale} size={180} accent={accent} background="#ffffff00" />
      </AbsoluteFill>
    </Sequence>
    <Sequence from={at(5.1)} durationInFrames={at(1.5)}><RippleCheck accent={accent} /></Sequence>
    <Sequence from={at(6.6)} durationInFrames={at(2.4)}><SeatSweep total={seats} label={soldLabel} accent={accent} /></Sequence>
    <Sequence from={at(8.6)} durationInFrames={at(2.4)}>
      <CapsuleBurst at={0.01} from={null} to={<AbsoluteFill>
        <SoldOutBurst headline={soldOut} accent={accent} />
        <PaperStubs />
      </AbsoluteFill>} />
    </Sequence>
    <Sequence from={at(10.4)}>
      <BandWipe at={0} from={null} to={<RiseWordmark text={brand} background={accent} />} />
    </Sequence>
  </AbsoluteFill>;
};
